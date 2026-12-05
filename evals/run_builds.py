#!/usr/bin/env python3
"""Run the baseline-versus-skill builds for an evaluation, headless, and record what each one cost.

The pilot was run by hand: the skill was read from a file path instead of installed, nobody recorded how its tokens
split between input and output, and the builder's report had to be rescued from its last message. This script makes
the runs repeatable and keeps the two conditions identical except for the skill.

Three steps, each its own command:

  prepare   One folder per (brief, condition, run). The builder works in an empty `work/` folder. For with-skill
            runs the skill is installed in it at .claude/skills/, from a git commit: the skill folder a plugin install
            delivers, so none of the scoring material (rubric, briefs, judge prompt, pilots, fixtures). The exact
            prompt is written beside `work/`, not inside it. Spends nothing.
  run       Runs `claude -p` in every `work/` folder that has no result yet, in a shuffled order that interleaves the
            conditions. SPENDS MONEY. Each run is capped by --max-budget-usd, the same cap for both conditions.
  collect   Reads the results: status, cost, time, tokens, permission denials, and whether a site was built. Writes
            costs.md, runs.json, each builder's report, and the manifests evals/convergence.py and evals/blind_copy.py
            take. With --check-sites it also runs the skill's scripts/check_site.py on each built site.

Usage (the defaults are Plan A: three briefs, three runs each, two conditions, eighteen builds):
    python3 evals/run_builds.py prepare ../wcwd-runs/plan-a              # or add --docker wcwd-builder (recommended)
    python3 evals/run_builds.py run ../wcwd-runs/plan-a --dry-run        # print the commands, spend nothing
    python3 evals/run_builds.py run ../wcwd-runs/plan-a --limit 2        # smoke test: one build per condition
    python3 evals/run_builds.py collect ../wcwd-runs/plan-a              # read costs.md and both reports first
    python3 evals/run_builds.py run ../wcwd-runs/plan-a                  # the rest
    python3 evals/run_builds.py collect ../wcwd-runs/plan-a --check-sites
    python3 evals/convergence.py ../wcwd-runs/plan-a/manifest.json --out ../wcwd-runs/plan-a/convergence

Two ways to run a build:

  * In Docker (prepare --docker IMAGE, run --env-file FILE). One throwaway container per build sees only that
    build's work/ folder and has an unrestricted shell, Python with Playwright, and Node. None of your files or
    your ~/.claude setup reach it. Build the image from evals/docker/Dockerfile. Recommended.
  * On this machine. The run folder must be outside this repository, with no CLAUDE.md, AGENTS.md, or project skills
    in any folder above it; `prepare` refuses otherwise. Only the commands in ALLOWED run without asking, and
    everything else is denied. On Windows builders use PowerShell and compound commands, so nearly everything is
    denied: the first smoke test showed it. Your user-level Claude Code setup (~/.claude) reaches both conditions.
"""
from __future__ import annotations

import argparse
import io
import json
import os
import random
import shutil
import statistics
import subprocess
import sys
import tarfile
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from blind_copy import strip_prompt_section  # noqa: E402
from skill_paths import REPO, SCRIPTS, SKILL_NAME, SKILL_REL  # noqa: E402

BRIEFS = REPO / "evals" / "briefs"
SKILL_PREFIX = f"Use the {SKILL_NAME} skill."
CONDITIONS = ("baseline", "with-skill")
PLAN_A_BRIEFS = ("studio-portfolio", "local-business", "docs-product")  # three unlike tones: a portfolio, a shop, docs
DEFAULT_MODEL = "claude-sonnet-5-5"  # the pilot's builder model
DEFAULT_BUDGET_USD = 5.0  # about three to six times the pilot's with-skill build; a cap, not an estimate
DEFAULT_TIMEOUT_MIN = 60
# Commits from before the plugin layout (Plans A to C) kept the skill at the repository root. For those, the copy
# keeps from evals/ only the checker SKILL.md told the builder to run: everything else there is scoring material
# (rubric, briefs, judge prompt), the pilots, or test tooling.
LEGACY_EVALS_KEPT = ("evals/check_site.py",)
# Agent configuration a builder would pick up from a folder above its working folder.
ANCESTOR_CONFIG = ("CLAUDE.md", "CLAUDE.local.md", "AGENTS.md", ".claude/skills", ".claude/settings.json",
                   ".claude/settings.local.json", ".claude/agents", ".claude/commands", ".agents/skills")
# Commands a builder may run without asking. Anything else is denied (nobody is there to approve it) and counted
# in collect's table, so a difference in denials between conditions is visible instead of silent.
ALLOWED = ["WebSearch", "WebFetch",
           "Bash(python *)", "Bash(python3 *)", "Bash(py *)", "Bash(node *)",
           "Bash(ls *)", "Bash(mkdir *)", "Bash(cp *)", "Bash(mv *)", "Bash(cat *)", "Bash(head *)", "Bash(tail *)",
           "Bash(wc *)", "Bash(find *)", "Bash(grep *)", "Bash(diff *)", "Bash(cd *)", "Bash(pwd)", "Bash(echo *)"]


# Environment variables a builder must not inherit from whatever launched this script. When the runner is started
# from inside a Claude Code session, the builders otherwise inherit that session's identity, effort setting, and
# messaging socket (CLAUDECODE, CLAUDE_EFFORT, CLAUDE_CODE_SESSION_ID, ...). PWD is reset to work/ as a precaution:
# it is inherited from the launching shell and names a different folder from the builder's real one.
# Kept: what Claude Code needs to authenticate and find the user's configuration.
ENV_KEEP = {"CLAUDE_CONFIG_DIR", "CLAUDE_CODE_OAUTH_TOKEN", "CLAUDE_CODE_USE_BEDROCK", "CLAUDE_CODE_USE_VERTEX"}
DOCKER = ["docker"]
AUTH_KEYS = ("CLAUDE_CODE_OAUTH_TOKEN", "ANTHROPIC_API_KEY")


class RunError(Exception):
    pass


# --------------------------------------------------------------------------
# Pure logic.
# --------------------------------------------------------------------------
def extract_prompt(brief_text: str) -> str:
    """The text block under the brief's '## Prompt' heading."""
    lines, in_section, in_block, out = brief_text.splitlines(), False, False, []
    for line in lines:
        if line.startswith("## "):
            if in_section:
                break
            in_section = line.strip() == "## Prompt"
            continue
        if not in_section:
            continue
        if line.strip().startswith("```"):
            if in_block:
                return "\n".join(out).strip()
            in_block = True
            continue
        if in_block:
            out.append(line)
    raise RunError("the brief has no ```text block under a '## Prompt' heading")


def build_prompt(brief_text: str, condition: str) -> str:
    """The brief's prompt, prefixed for with-skill runs as each brief says, followed by the brief itself.

    The brief is appended without its Prompt section, which names the with-skill prefix, so the two conditions
    receive identical text apart from the first sentence."""
    if condition not in CONDITIONS:
        raise RunError(f"unknown condition {condition!r}")
    prompt = extract_prompt(brief_text)
    if condition == "with-skill":
        prompt = f"{SKILL_PREFIX} {prompt}"
    return f"{prompt}\n\nThe brief:\n\n{strip_prompt_section(brief_text)}"


def run_order(briefs: list[str], runs: int, seed: int) -> list[dict]:
    """Round r holds run r of every (brief, condition), shuffled. Conditions interleave, so a drift during the batch
    (a model update, rate limiting, the time of day) lands on both conditions instead of on whichever ran last."""
    rng, order = random.Random(seed), []
    for n in range(1, runs + 1):
        round_ = [{"brief": b, "condition": c, "run": n} for b in briefs for c in CONDITIONS]
        rng.shuffle(round_)
        order.extend(round_)
    for item in order:
        item["dir"] = f"runs/{item['brief']}/{item['condition']}-{item['run']}"
    return order


def settings_for(allowed: list[str]) -> dict:
    return {"permissions": {"allow": list(allowed), "defaultMode": "acceptEdits"}}


def docker_command(plan: dict, work: Path, name: str, env_file: Path | None, docker: list[str] | None = None) -> list[str]:
    """One throwaway container per build, which sees only that build's work/ folder.

    Inside it the builder has an unrestricted shell (--dangerously-skip-permissions): the container is the boundary,
    so nothing has to be approved and nothing is denied, for either condition. Authentication comes from env_file
    (CLAUDE_CODE_OAUTH_TOKEN from `claude setup-token`, or ANTHROPIC_API_KEY), passed by file so the secret never
    appears in a command line or in plan.json."""
    cmd = [*(docker or DOCKER), "run", "--rm", "-i", "--name", name, "--shm-size=1g",
           "-v", f"{work}:/work", "-w", "/work"]
    if env_file:
        cmd += ["--env-file", str(env_file)]
    return cmd + [plan["docker"]["image"], "claude", "-p",
                  "--model", plan["model"],
                  "--output-format", "json",
                  "--max-budget-usd", f"{plan['max_budget_usd']:g}",
                  "--strict-mcp-config",
                  "--dangerously-skip-permissions",
                  "--no-session-persistence"]


def container_name(item: dict) -> str:
    return f"wcwd-{item['brief']}-{item['condition']}-{item['run']}-{os.getpid()}"


def command(plan: dict, claude: list[str], settings_path: Path) -> list[str]:
    """The claude invocation for one run on this machine. The prompt goes on stdin, not in argv, so no shell or
    Windows .cmd shim can mangle its newlines or quotes."""
    return [*claude, "-p",
            "--model", plan["model"],
            "--output-format", "json",
            "--max-budget-usd", f"{plan['max_budget_usd']:g}",
            "--settings", str(settings_path),
            "--setting-sources", "project",
            "--strict-mcp-config",
            "--permission-prompts", "none",
            "--no-session-persistence"]


def builder_env(base: dict, work: Path) -> dict:
    """The environment for one builder: the caller's, minus any Claude Code session state, with PWD set to work/."""
    env = {k: v for k, v in base.items()
           if not (k.upper().startswith("CLAUDE") and k.upper() not in ENV_KEEP) and k.upper() not in ("PWD", "OLDPWD")}
    env["PWD"] = str(work)
    return env


def parse_result(text: str) -> dict:
    """The fields collect needs from `claude -p --output-format json`. Missing fields come back as None, so a change
    in the output format shows up as blanks in the table instead of a crash."""
    try:
        data = json.loads(text)
    except (json.JSONDecodeError, TypeError):
        return {"parsed": False}
    if isinstance(data, list):  # some versions emit the whole message list; the result is the last entry
        data = next((d for d in reversed(data) if isinstance(d, dict) and d.get("type") == "result"), {})
    if not isinstance(data, dict):
        return {"parsed": False}
    usage = data.get("usage") or {}
    return {
        "parsed": True,
        "subtype": data.get("subtype"),
        "is_error": bool(data.get("is_error")),
        "cost_usd": data.get("total_cost_usd"),
        "duration_ms": data.get("duration_ms"),
        "turns": data.get("num_turns"),
        "input_tokens": usage.get("input_tokens"),
        "output_tokens": usage.get("output_tokens"),
        "cache_read_tokens": usage.get("cache_read_input_tokens"),
        "cache_write_tokens": usage.get("cache_creation_input_tokens"),
        "models": sorted((data.get("modelUsage") or {}).keys()),
        "denials": len(data.get("permission_denials") or []),
        "report": data.get("result") if isinstance(data.get("result"), str) else None,
    }


def status_of(parsed: dict | None, meta: dict | None, has_site: bool) -> str:
    if parsed is None:
        return "pending"
    if meta and meta.get("timed_out"):
        return "timeout"
    if not parsed.get("parsed"):
        return "error"
    if "budget" in str(parsed.get("subtype") or ""):
        return "budget"  # stopped by the cap: the site, if any, is unfinished
    if parsed.get("is_error") or (meta and meta.get("exit_code") not in (0, None)):
        return "error"
    return "ok" if has_site else "no-site"


def summarize(rows: list[dict]) -> dict:
    """Per condition: how many runs finished, and the spread of cost, time, and tokens over the runs that have a result."""
    out = {}
    for cond in sorted({r["condition"] for r in rows}):
        mine = [r for r in rows if r["condition"] == cond]
        done = [r for r in mine if r["status"] != "pending"]
        costs = [r["cost_usd"] for r in done if isinstance(r.get("cost_usd"), (int, float))]
        minutes = [r["duration_ms"] / 60000 for r in done if isinstance(r.get("duration_ms"), (int, float))]
        tokens = {k: sum(r.get(k) or 0 for r in done)
                  for k in ("input_tokens", "output_tokens", "cache_read_tokens", "cache_write_tokens")}
        out[cond] = {
            "runs": len(mine), "finished": len(done),
            "statuses": {s: sum(r["status"] == s for r in mine) for s in sorted({r["status"] for r in mine})},
            "cost_total": round(sum(costs), 4) if costs else None,
            "cost_mean": round(statistics.mean(costs), 4) if costs else None,
            "cost_min": min(costs) if costs else None, "cost_max": max(costs) if costs else None,
            "minutes_mean": round(statistics.mean(minutes), 1) if minutes else None,
            "minutes_max": round(max(minutes), 1) if minutes else None,
            "denials": sum(r.get("denials") or 0 for r in done),
            "tokens": tokens,
        }
    return out


def money(v) -> str:
    return "n/a" if v is None else f"${v:.2f}"


def render_costs(plan: dict, rows: list[dict]) -> str:
    s = summarize(rows)
    out = ["# Build costs", "",
           f"Model `{plan['model']}`, skill commit `{plan['skill_commit'][:12]}`, cap {money(plan['max_budget_usd'])} per run. "
           "Costs are what Claude Code reported (`total_cost_usd`), computed at API prices.", "",
           "| Condition | Finished | Statuses | Total | Mean | Min | Max | Mean minutes | Denied commands |",
           "| --- | --- | --- | --- | --- | --- | --- | --- | --- |"]
    for cond, v in s.items():
        statuses = ", ".join(f"{k} {n}" for k, n in v["statuses"].items())
        out.append(f"| {cond} | {v['finished']} of {v['runs']} | {statuses} | {money(v['cost_total'])} | {money(v['cost_mean'])} | "
                   f"{money(v['cost_min'])} | {money(v['cost_max'])} | {v['minutes_mean'] if v['minutes_mean'] is not None else 'n/a'} | "
                   f"{v['denials']} |")
    out += ["", "## Tokens", "", "| Condition | Input | Output | Cache read | Cache write |", "| --- | --- | --- | --- | --- |"]
    for cond, v in s.items():
        t = v["tokens"]
        out.append(f"| {cond} | {t['input_tokens']:,} | {t['output_tokens']:,} | {t['cache_read_tokens']:,} | {t['cache_write_tokens']:,} |")
    out += ["", "## Runs", "", "| Brief | Condition | Run | Status | Cost | Minutes | Turns | Denied |", "| --- | --- | --- | --- | --- | --- | --- | --- |"]
    for r in sorted(rows, key=lambda r: (r["brief"], r["condition"], r["run"])):
        mins = f"{r['duration_ms'] / 60000:.1f}" if isinstance(r.get("duration_ms"), (int, float)) else ""
        out.append(f"| {r['brief']} | {r['condition']} | {r['run']} | {r['status']} | "
                   f"{money(r.get('cost_usd')) if r.get('cost_usd') is not None else ''} | {mins} | {r.get('turns') or ''} | {r.get('denials') or 0} |")
    flagged = [r for r in rows if r["status"] in ("error", "timeout", "budget", "no-site")]
    if flagged:
        out += ["", "## Needs a look", ""]
        notes = {"error": "the run failed; read stderr.txt and result.json",
                 "timeout": "killed at the time limit; the site, if any, is unfinished",
                 "budget": "stopped by the spending cap; the site, if any, is unfinished",
                 "no-site": "finished without work/site/index.html; the builder may have used another folder"}
        out += [f"- {r['dir']}: {r['status']}, {notes[r['status']]}." for r in flagged]
        out += ["", "Unfinished runs are left out of the manifests. Re-run them (delete their result.json) or count them as "
                "failures; do not quietly drop them, or the comparison favours whichever condition failed more."]
    return "\n".join(out) + "\n"


# --------------------------------------------------------------------------
# Files and processes.
# --------------------------------------------------------------------------
def config_above(root: Path) -> list[Path]:
    """Agent configuration in any folder above `root` that a builder working below it would read.
    ~/.claude and ~/.agents are the user-level setup and apply everywhere, so they are not counted."""
    found, home = [], Path.home().resolve()
    for parent in root.resolve().parents:
        for name in ANCESTOR_CONFIG:
            if parent == home and name.startswith((".claude/", ".agents/")):
                continue
            if (parent / name).exists():
                found.append(parent / name)
    return found


def git(*args: str, repo: Path = REPO) -> bytes:
    try:
        return subprocess.run(["git", *args], cwd=repo, check=True, capture_output=True).stdout
    except (OSError, subprocess.CalledProcessError) as exc:
        raise RunError(f"git {' '.join(args)} failed: {exc}")


def install_skill(dest: Path, commit: str, repo: Path = REPO) -> tuple[int, str]:
    """Extract the skill at `commit` into dest as a plugin install delivers it: the skill folder and nothing else.

    Returns the number of files and where in the repository they came from. A commit from before the plugin layout
    has no skill folder; its root is installed instead, minus evals/ apart from LEGACY_EVALS_KEPT, as Plans A to C were.
    """
    try:
        git("cat-file", "-e", f"{commit}:{SKILL_REL}", repo=repo)
    except RunError:
        source, tree = "repository root (layout before the plugin)", commit
    else:
        source, tree = SKILL_REL, f"{commit}:{SKILL_REL}"
    archive = tarfile.open(fileobj=io.BytesIO(git("archive", "--format=tar", tree, repo=repo)))
    keep = []
    for member in archive.getmembers():
        name = member.name
        if tree == commit and (name == "evals" or name.startswith("evals/")):
            if name not in LEGACY_EVALS_KEPT and name != "evals":
                continue
        keep.append(member)
    dest.mkdir(parents=True, exist_ok=True)
    archive.extractall(dest, members=keep, filter="data")
    return sum(m.isfile() for m in keep), source


def tool_version(cmd: list[str]) -> str | None:
    try:
        out = subprocess.run([*cmd, "--version"], capture_output=True, text=True, timeout=30)
        return out.stdout.strip() or None
    except (OSError, subprocess.SubprocessError):
        return None


def preflight_python() -> str | None:
    """SKILL.md tells the builder to run its `scripts/check_site.py`, which needs Playwright. Without it the
    with-skill builder cannot run its checker, which changes what is being compared."""
    for exe in ("python3", "python"):
        path = shutil.which(exe)
        if not path:
            continue
        try:
            ok = subprocess.run([path, "-c", "import playwright"], capture_output=True, timeout=60).returncode == 0
        except (OSError, subprocess.SubprocessError):
            ok = False
        if exe == "python3" and ok:
            return None
        if ok:
            return ("`python3` is not on PATH, only `python`. The skill's instructions say `python3`; the builder will "
                    "usually adapt, but put a python3 with Playwright on PATH to avoid wasting its turns.")
    return ("no Python with Playwright on PATH. With-skill builders will not be able to run the skill's check_site.py. "
            "Install it (pip install playwright && python -m playwright install chromium) before `run`.")


def docker_image(image: str) -> dict:
    """The image's id and the Claude Code version inside it, so plan.json records exactly what built the sites."""
    try:
        image_id = subprocess.run([*DOCKER, "image", "inspect", "--format", "{{.Id}}", image], capture_output=True,
                                  text=True, timeout=60, check=True).stdout.strip()
    except (OSError, subprocess.SubprocessError) as exc:
        raise RunError(f"docker image {image!r} not found; build it first (see evals/docker/Dockerfile): {exc}")
    version = tool_version([*DOCKER, "run", "--rm", image, "claude"])
    return {"image": image, "image_id": image_id, "claude_version": version}


def check_env_file(path: Path | None) -> None:
    """Fail early, without printing the secret, if the container would have no way to log in."""
    if path is None:
        raise RunError("Docker runs need --env-file: a file with one line, CLAUDE_CODE_OAUTH_TOKEN=... (from "
                       "`claude setup-token`) or ANTHROPIC_API_KEY=...")
    try:
        keys = {line.split("=", 1)[0].strip() for line in path.read_text(encoding="utf-8").splitlines() if "=" in line}
    except OSError as exc:
        raise RunError(f"cannot read --env-file {path}: {exc}")
    if not keys & set(AUTH_KEYS):
        raise RunError(f"{path} sets neither {' nor '.join(AUTH_KEYS)}")


def prepare(root: Path, briefs: list[str], runs: int, seed: int, model: str, budget: float, commit: str,
            claude: list[str] | None = None, repo: Path = REPO, docker: str | None = None) -> dict:
    root = root.resolve()
    if repo.resolve() in (root, *root.parents):
        raise RunError(f"{root} is inside this repository; a builder there could read the rubric and the briefs. "
                       "Choose a folder outside it.")
    above = [] if docker else config_above(root)  # a container sees only work/, so folders above it cannot leak
    if above:
        raise RunError("agent configuration above the run folder would reach the builders:\n  "
                       + "\n  ".join(map(str, above)) + "\nChoose a folder with none of these above it.")
    if root.exists() and any(root.iterdir()):
        raise RunError(f"{root} is not empty; use a new folder for each batch so runs never mix")
    if runs < 1:
        raise RunError("--runs must be at least 1")
    texts = {}
    for b in briefs:
        path = BRIEFS / f"{b}.md"
        if not path.is_file():
            raise RunError(f"no brief {path}")
        texts[b] = path.read_text(encoding="utf-8")
        extract_prompt(texts[b])  # fail before creating anything

    container = docker_image(docker) if docker else None
    full = git("rev-parse", commit, repo=repo).decode().strip()
    dirty = bool(git("status", "--porcelain", repo=repo).strip())
    root.mkdir(parents=True, exist_ok=True)
    (root / "briefs").mkdir()
    for b, text in texts.items():
        (root / "briefs" / f"{b}.md").write_text(text, encoding="utf-8")
    (root / "settings.json").write_text(json.dumps(settings_for(ALLOWED), indent=2) + "\n", encoding="utf-8")

    order = run_order(briefs, runs, seed)
    files_installed, installed_from = None, None
    for item in order:
        run_dir = root / item["dir"]
        work = run_dir / "work"
        work.mkdir(parents=True)
        (run_dir / "prompt.txt").write_text(build_prompt(texts[item["brief"]], item["condition"]), encoding="utf-8")
        if item["condition"] == "with-skill":
            files_installed, installed_from = install_skill(work / ".claude" / "skills" / SKILL_NAME, full, repo=repo)

    plan = {
        "created": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "skill_commit": full,
        "skill_tree_dirty": dirty,
        "skill_files_installed": files_installed,
        "skill_installed_from": installed_from,
        "model": model,
        "max_budget_usd": budget,
        "seed": seed,
        "briefs": briefs,
        "runs_per_cell": runs,
        "conditions": list(CONDITIONS),
        "claude_version": (container["claude_version"] if container else tool_version(claude) if claude else None),
        "docker": container,
        "allowed_without_asking": "everything, inside the container" if container else ALLOWED,
        "order": order,
    }
    (root / "plan.json").write_text(json.dumps(plan, indent=2) + "\n", encoding="utf-8")
    return plan


def load_plan(root: Path) -> dict:
    try:
        return json.loads((root / "plan.json").read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise RunError(f"{root} has no readable plan.json (run `prepare` first): {exc}")


def has_result(run_dir: Path) -> bool:
    path = run_dir / "result.json"
    return path.is_file() and parse_result(path.read_text(encoding="utf-8", errors="replace")).get("parsed", False)


def execute(run_dir: Path, cmd: list[str], timeout_s: float, container: str | None = None) -> dict:
    """Run one build. Writes result.json (claude's stdout), stderr.txt, and meta.json."""
    prompt = (run_dir / "prompt.txt").read_bytes()
    start, timed_out, code = time.time(), False, None
    try:
        work = (run_dir / "work").resolve()
        proc = subprocess.run(cmd, cwd=work, env=builder_env(dict(os.environ), work), input=prompt, capture_output=True,
                              timeout=timeout_s)
        stdout, stderr, code = proc.stdout, proc.stderr, proc.returncode
    except subprocess.TimeoutExpired as exc:
        stdout, stderr, timed_out = exc.stdout or b"", exc.stderr or b"", True
        if container:  # killing the docker client does not stop the container; stop it, or it keeps spending
            subprocess.run([*DOCKER, "rm", "-f", container], capture_output=True, check=False)
    meta = {"started": datetime.fromtimestamp(start, timezone.utc).isoformat(timespec="seconds"),
            "wall_seconds": round(time.time() - start, 1), "exit_code": code, "timed_out": timed_out}
    (run_dir / "result.json").write_bytes(stdout)
    (run_dir / "stderr.txt").write_bytes(stderr)
    (run_dir / "meta.json").write_text(json.dumps(meta, indent=2) + "\n", encoding="utf-8")
    return meta


def pick(pending: list[dict], limit: int | None) -> list[dict]:
    """The next `limit` runs, starting with one of each condition, so a smoke test exercises both."""
    if not limit:
        return pending
    picked = [first for c in CONDITIONS if (first := next((i for i in pending if i["condition"] == c), None))]
    picked += [i for i in pending if i not in picked]
    return picked[:limit]


def run(root: Path, claude: list[str] | None, jobs: int = 1, dry_run: bool = False,
        timeout_min: float = DEFAULT_TIMEOUT_MIN, limit: int | None = None, env_file: Path | None = None,
        out=sys.stdout) -> list[dict]:
    root = root.resolve()
    plan = load_plan(root)
    settings = root / "settings.json"
    if plan.get("docker"):
        check_env_file(env_file)
    elif not claude:
        raise RunError("`claude` is not on PATH; pass --claude")

    def cmd_for(item) -> list[str]:
        if plan.get("docker"):
            return docker_command(plan, (root / item["dir"] / "work").resolve(), container_name(item), env_file)
        return command(plan, claude, settings)

    pending = [item for item in plan["order"] if not has_result(root / item["dir"])]
    todo = pick(pending, limit)
    ceiling = len(todo) * plan["max_budget_usd"]
    print(f"{len(pending)} of {len(plan['order'])} runs to go; running {len(todo)} now. Spending ceiling: {money(ceiling)} "
          f"({money(plan['max_budget_usd'])} per run); expect much less.", file=out)
    if dry_run:
        for item in todo:
            print(f"  cd {root / item['dir'] / 'work'} && {' '.join(cmd_for(item))} < ../prompt.txt", file=out)
        return []

    def one(item):
        meta = execute(root / item["dir"], cmd_for(item), timeout_min * 60,
                       container=container_name(item) if plan.get("docker") else None)
        parsed = parse_result((root / item["dir"] / "result.json").read_text(encoding="utf-8", errors="replace"))
        print(f"  {item['dir']}: exit {meta['exit_code']}, {meta['wall_seconds']:.0f}s, "
              f"{money(parsed.get('cost_usd')) if parsed.get('parsed') else 'no result'}", file=out, flush=True)
        return {**item, **meta}

    if jobs <= 1:
        return [one(item) for item in todo]
    with ThreadPoolExecutor(max_workers=jobs) as pool:
        return list(pool.map(one, todo))


def collect(root: Path, check_sites: bool = False, python: str = sys.executable) -> list[dict]:
    root = root.resolve()
    plan = load_plan(root)
    rows = []
    for item in plan["order"]:
        run_dir = root / item["dir"]
        parsed = meta = None
        if (run_dir / "result.json").is_file():
            parsed = parse_result((run_dir / "result.json").read_text(encoding="utf-8", errors="replace"))
        if (run_dir / "meta.json").is_file():
            meta = json.loads((run_dir / "meta.json").read_text(encoding="utf-8"))
        site = run_dir / "work" / "site"
        has_site = (site / "index.html").is_file()
        row = {**item, "status": status_of(parsed, meta, has_site)}
        if parsed and parsed.get("parsed"):
            row.update({k: v for k, v in parsed.items() if k not in ("parsed", "report")})
            if parsed.get("report"):
                (run_dir / "report.md").write_text(parsed["report"], encoding="utf-8")
        rows.append(row)

    done = [r for r in rows if r["status"] == "ok"]
    if check_sites:
        for r in done:
            out = root / "checks" / r["brief"] / f"{r['condition']}-{r['run']}"
            if not (out / "site-check.json").is_file():
                subprocess.run([python, str(SCRIPTS / "check_site.py"), str(root / r["dir"] / "work" / "site"),
                                "--out", str(out)], check=False)
    manifest = {"runs": [{"brief": r["brief"], "condition": r["condition"], "run": r["run"], "site": f"{r['dir']}/work/site"}
                         for r in done]}
    (root / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    for b in plan["briefs"]:
        mine = [r for r in done if r["brief"] == b]
        blind = {"brief": f"briefs/{b}.md",
                 "runs": [{"condition": r["condition"], "run": r["run"], "site": f"{r['dir']}/work/site",
                           "check": f"checks/{b}/{r['condition']}-{r['run']}"} for r in mine]}
        (root / f"manifest-{b}.json").write_text(json.dumps(blind, indent=2) + "\n", encoding="utf-8")
    (root / "runs.json").write_text(json.dumps(rows, indent=2) + "\n", encoding="utf-8")
    (root / "costs.md").write_text(render_costs(plan, rows), encoding="utf-8")
    return rows


def main(argv: list[str] | None = None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(errors="replace")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="step", required=True)
    p = sub.add_parser("prepare", help="create the run folders; spends nothing")
    p.add_argument("root", type=Path)
    p.add_argument("--briefs", nargs="+", default=list(PLAN_A_BRIEFS),
                   help=f"brief names from evals/briefs (default: {' '.join(PLAN_A_BRIEFS)})")
    p.add_argument("--runs", type=int, default=3, help="runs per brief and condition (default 3, the minimum that is not anecdotal)")
    p.add_argument("--seed", type=int, default=None, help="seed for the run order (default: random, recorded in plan.json)")
    p.add_argument("--model", default=DEFAULT_MODEL)
    p.add_argument("--max-budget-usd", type=float, default=DEFAULT_BUDGET_USD, help="cap per run, the same for both conditions")
    p.add_argument("--commit", default="HEAD", help="skill commit to install (default HEAD; uncommitted changes are not included)")
    p.add_argument("--claude", default=shutil.which("claude"), help="path to the claude executable")
    p.add_argument("--docker", metavar="IMAGE", default=None,
                   help="run every build in a throwaway container from this image (see evals/docker/Dockerfile)")
    r = sub.add_parser("run", help="run the builds that have no result yet; SPENDS MONEY")
    r.add_argument("root", type=Path)
    r.add_argument("--dry-run", action="store_true", help="print the commands and the spending ceiling, run nothing")
    r.add_argument("--jobs", type=int, default=1, help="builds at once (default 1)")
    r.add_argument("--timeout-min", type=float, default=DEFAULT_TIMEOUT_MIN)
    r.add_argument("--limit", type=int, default=None,
                   help="run only this many, starting with one of each condition (use 2 for a smoke test)")
    r.add_argument("--claude", default=shutil.which("claude"), help="path to the claude executable")
    r.add_argument("--env-file", type=Path, default=None,
                   help="Docker runs: file with CLAUDE_CODE_OAUTH_TOKEN=... or ANTHROPIC_API_KEY=... for the containers")
    c = sub.add_parser("collect", help="summarize costs and write the manifests")
    c.add_argument("root", type=Path)
    c.add_argument("--check-sites", action="store_true", help="also run the skill's check_site.py on each built site (needs Playwright)")
    args = ap.parse_args(argv)

    try:
        if args.step == "prepare":
            seed = args.seed if args.seed is not None else random.SystemRandom().randrange(2**31)
            plan = prepare(args.root, args.briefs, args.runs, seed, args.model, args.max_budget_usd, args.commit,
                           claude=[args.claude] if args.claude else None, docker=args.docker)
            n = len(plan["order"])
            print(f"Prepared {n} runs in {args.root.resolve()} (skill {plan['skill_commit'][:12]}, model {plan['model']}, "
                  f"seed {seed}). Nothing has run yet.")
            if plan["skill_tree_dirty"]:
                print("Note: this repository has uncommitted changes. They are NOT in the installed skill, which is the commit above.")
            if plan["docker"]:
                print(f"Builds will run in containers from {plan['docker']['image']} ({plan['claude_version']}); "
                      "`run` needs --env-file.")
            else:
                if not args.claude:
                    print("Note: `claude` is not on PATH; pass --claude to `run`.")
                warning = preflight_python()
                if warning:
                    print(f"Warning: {warning}")
            print(f"Most this batch can spend: {money(n * plan['max_budget_usd'])}. "
                  f"Next: python3 evals/run_builds.py run {args.root} --dry-run")
        elif args.step == "run":
            run(args.root, [args.claude] if args.claude else None, jobs=args.jobs, dry_run=args.dry_run,
                timeout_min=args.timeout_min, limit=args.limit,
                env_file=args.env_file.resolve() if args.env_file else None)
            if not args.dry_run:
                print(f"Next: python3 evals/run_builds.py collect {args.root} --check-sites")
        else:
            rows = collect(args.root, check_sites=args.check_sites)
            ok = sum(r["status"] == "ok" for r in rows)
            print(f"{ok} of {len(rows)} runs built a site. See {args.root.resolve() / 'costs.md'}.")
            print(f"Next: python3 evals/convergence.py {args.root / 'manifest.json'} --out {args.root / 'convergence'}")
    except RunError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
