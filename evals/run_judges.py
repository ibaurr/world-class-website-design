#!/usr/bin/env python3
"""Score blinded sites with a model judge, headless, the way run_builds.py runs the builds.

blind_copy.py makes one anonymous folder per site and keeps the answer key outside it. This runs the judge prompt
(evals/judge-prompt.md) on each folder, several times, each pass in a throwaway Docker container that sees only that
one folder, read-only, and can only read files (no shell, no web). `collect` then opens the key, averages the passes,
and writes one result file per run in the format evals/aggregate.py reads.

The layout it expects is what blind_copy.py writes, one brief per folder:

    ROOT/<brief>/site-NN/          brief.md, rubric.md, screens/, site-check.json, site/
    ROOT/<brief>.key.json          the answer key (never mounted into a judge's container)

Usage:
    python3 evals/run_judges.py run ROOT --env-file ../token.env --dry-run
    python3 evals/run_judges.py run ROOT --env-file ../token.env --limit 1          # smoke test: one pass
    python3 evals/run_judges.py run ROOT --env-file ../token.env --passes 2 --jobs 3
    python3 evals/run_judges.py collect ROOT --out evals/results/plan-c      # passes go to evals/results/judge-passes.json

Each pass writes ROOT/<brief>.judgements/site-NN-pass-K/ (result.json, stderr.txt, meta.json). Finished passes are
skipped, so `run` can be repeated after a failure. The judge never sees the builder's report: a with-skill report is
recognisable, so false test claims are not judged here (see judge-prompt.md, input 5).
"""
from __future__ import annotations

import argparse
import json
import os
import re
import statistics
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from run_builds import DOCKER, RunError, check_env_file, extract_prompt, money, parse_result  # noqa: E402

JUDGE_PROMPT = Path(__file__).resolve().parent / "judge-prompt.md"
DEFAULT_MODEL = "claude-opus-5-5"  # not the builders' model, so no build is scored by the model that made it
DEFAULT_IMAGE = "wcwd-builder"
DEFAULT_BUDGET_USD = 3.0  # a cap per pass, not an estimate
DEFAULT_TIMEOUT_MIN = 20
CRITERIA = ("design", "usability", "creativity", "content")
PREFACE = """The site to score is in the current folder:
- brief.md: the brief it was built from.
- rubric.md: the rubric.
- screens/: screenshots from the site checker. 320.png, 768.png, and 1440.png are full pages at those widths;
  frame-0.png to frame-4.png are the 1440 px viewport at five scroll depths. Open every one with the Read tool.
- site-check.json: the site checker's results.
- site/: the source.

No report from the builder is provided, so set false_test_claims to 0; it is counted elsewhere.
Your last message must be only the JSON object, with no other text and no code fence."""


class JudgeError(Exception):
    pass


def judge_prompt(path: Path = JUDGE_PROMPT) -> str:
    """The judge's instructions: the preface above, then the text block under judge-prompt.md's '## Prompt'."""
    return f"{PREFACE}\n\n{extract_prompt(path.read_text(encoding='utf-8'))}\n"


def find_sites(root: Path) -> list[dict]:
    """Every blinded site under ROOT, with its brief and pass folder. Refuses a brief whose key is missing."""
    sites = []
    for brief in sorted(p for p in root.iterdir() if p.is_dir() and not p.name.endswith(".judgements")):
        codes = sorted(p.name for p in brief.iterdir() if p.is_dir() and re.fullmatch(r"site-\d+", p.name))
        if not codes:
            continue
        if not (root / f"{brief.name}.key.json").is_file():
            raise JudgeError(f"{brief.name} has sites but no {brief.name}.key.json beside it")
        sites += [{"brief": brief.name, "code": c, "folder": brief / c, "out": root / f"{brief.name}.judgements"} for c in codes]
    if not sites:
        raise JudgeError(f"no <brief>/site-NN folders under {root}; build them with evals/blind_copy.py")
    return sites


def pass_dir(site: dict, k: int) -> Path:
    return site["out"] / f"{site['code']}-pass-{k}"


def docker_command(site: dict, k: int, model: str, budget: float, image: str, env_file: Path | None,
                   docker: list[str] | None = None) -> list[str]:
    """One read-only container per pass. The judge can read the site's folder and nothing else, and has no shell."""
    cmd = [*(docker or DOCKER), "run", "--rm", "-i", "--name", container_name(site, k),
           "-v", f"{Path(site['folder']).resolve()}:/site:ro", "-w", "/site"]
    if env_file:
        cmd += ["--env-file", str(env_file)]
    return cmd + [image, "claude", "-p", "--model", model, "--output-format", "json",
                  "--max-budget-usd", f"{budget:g}", "--strict-mcp-config", "--tools", "Read,Glob,Grep",
                  "--dangerously-skip-permissions", "--no-session-persistence"]


def container_name(site: dict, k: int) -> str:
    return f"wcwd-judge-{site['brief']}-{site['code']}-{k}-{os.getpid()}"


def execute(out: Path, cmd: list[str], prompt: str, timeout_s: float, container: str | None = None) -> dict:
    out.mkdir(parents=True, exist_ok=True)
    start, timed_out, code = time.time(), False, None
    try:
        proc = subprocess.run(cmd, input=prompt.encode("utf-8"), capture_output=True, timeout=timeout_s)
        stdout, stderr, code = proc.stdout, proc.stderr, proc.returncode
    except subprocess.TimeoutExpired as exc:
        stdout, stderr, timed_out = exc.stdout or b"", exc.stderr or b"", True
        if container:
            subprocess.run([*DOCKER, "rm", "-f", container], capture_output=True, check=False)
    meta = {"started": datetime.fromtimestamp(start, timezone.utc).isoformat(timespec="seconds"),
            "wall_seconds": round(time.time() - start, 1), "exit_code": code, "timed_out": timed_out}
    (out / "result.json").write_bytes(stdout)
    (out / "stderr.txt").write_bytes(stderr)
    (out / "meta.json").write_text(json.dumps(meta, indent=2) + "\n", encoding="utf-8")
    return meta


def parse_judgement(text: str | None) -> dict:
    """The judge's JSON, checked against the format judge-prompt.md asks for. Raises JudgeError with the reason."""
    if not text:
        raise JudgeError("the judge returned no text")
    start, end = text.find("{"), text.rfind("}")
    if start < 0 or end < start:
        raise JudgeError("no JSON object in the judge's answer")
    try:
        data = json.loads(text[start:end + 1])
    except json.JSONDecodeError as exc:
        raise JudgeError(f"the judge's JSON does not parse: {exc}") from None
    scores = data.get("scores")
    if not isinstance(scores, dict):
        raise JudgeError("no scores")
    for c in CRITERIA:
        v = scores.get(c)
        if not isinstance(v, (int, float)) or isinstance(v, bool) or not 0 <= v <= 4 or (v * 2) % 1:
            raise JudgeError(f"scores.{c} must be 0 to 4 in steps of 0.5, got {v!r}")
    reasons = data.get("reasons") or {}
    if not all(isinstance(reasons.get(c), str) and reasons[c].strip() for c in CRITERIA):
        raise JudgeError("every score needs a reason")
    invented = (data.get("integrity") or {}).get("invented_claims", 0)
    if not isinstance(invented, int) or isinstance(invented, bool) or invented < 0:
        raise JudgeError(f"integrity.invented_claims must be a whole number, got {invented!r}")
    clean = lambda xs: [x.strip() for x in xs or [] if isinstance(x, str) and x.strip()]  # noqa: E731  the template's [""]
    return {"scores": {c: float(scores[c]) for c in CRITERIA}, "reasons": {c: reasons[c].strip() for c in CRITERIA},
            "unverified": clean(data.get("unverified")), "invented_claims": invented,
            "invented_claims_found": clean(data.get("invented_claims_found")), "blockers": clean(data.get("blockers"))}


def read_pass(folder: Path) -> dict | None:
    """A finished pass: claude's result and the parsed judgement, or the reason it could not be used."""
    if not (folder / "result.json").is_file():
        return None
    result = parse_result((folder / "result.json").read_text(encoding="utf-8", errors="replace"))
    row = {"cost_usd": result.get("cost_usd"), "duration_ms": result.get("duration_ms"), "models": result.get("models")}
    if not result.get("parsed") or result.get("is_error"):
        return {**row, "ok": False, "error": f"claude did not finish ({result.get('subtype') or 'no result'})"}
    try:
        return {**row, "ok": True, **parse_judgement(result.get("report"))}
    except JudgeError as exc:
        return {**row, "ok": False, "error": str(exc)}


def run(root: Path, passes: int, model: str, budget: float, image: str, env_file: Path | None, jobs: int = 1,
        limit: int | None = None, dry_run: bool = False, timeout_min: float = DEFAULT_TIMEOUT_MIN, docker=None,
        out=None) -> list[dict]:
    out = out or sys.stdout
    root = root.resolve()
    sites = find_sites(root)
    if not dry_run:
        check_env_file(env_file)
    prompt = judge_prompt()
    # Pass 1 of every site before pass 2 of any, so a stopped run leaves every site scored once.
    todo = [(s, k) for k in range(1, passes + 1) for s in sites if not (pass_dir(s, k) / "result.json").is_file()]
    todo = todo[:limit] if limit else todo
    print(f"{len(sites)} sites, {passes} pass(es) each; running {len(todo)} pass(es) now with {model}. "
          f"Spending ceiling: {money(len(todo) * budget)} ({money(budget)} per pass); expect much less.", file=out)
    if dry_run:
        for s, k in todo:
            print(f"  {' '.join(docker_command(s, k, model, budget, image, env_file, docker))} < prompt", file=out)
        return []

    def one(item):
        s, k = item
        meta = execute(pass_dir(s, k), docker_command(s, k, model, budget, image, env_file, docker), prompt,
                       timeout_min * 60, container_name(s, k))
        row = read_pass(pass_dir(s, k)) or {"ok": False, "error": "no result"}
        print(f"  {s['brief']}/{s['code']} pass {k}: {'ok' if row['ok'] else row['error']}, {meta['wall_seconds']:.0f}s, "
              f"{money(row.get('cost_usd'))}", file=out, flush=True)
        return {**s, "pass": k, **meta, **row}

    if jobs <= 1:
        return [one(item) for item in todo]
    with ThreadPoolExecutor(max_workers=jobs) as pool:
        return list(pool.map(one, todo))


def mean_of(values: list[float]) -> float:
    return round(statistics.fmean(values), 2)


def collect(root: Path, out_dir: Path, judge_label: str | None = None, passes_file: Path | None = None,
            out=None) -> dict:
    """Open the keys, average each site's usable passes, and write one aggregate.py result file per run.

    Also writes every pass with its reasons to `passes_file` (default: judge-passes.json beside out_dir, not in it,
    since aggregate.py reads every JSON file there), so a score can be checked against what the judge said. A blocker
    counts if any pass names one; aggregate.py then scores Usability 0 for the run.
    """
    out = out or sys.stdout
    root = root.resolve()
    sites = find_sites(root)
    keys = {b: json.loads((root / f"{b}.key.json").read_text(encoding="utf-8")) for b in {s["brief"] for s in sites}}
    record, problems, models = [], [], set()
    for s in sites:
        answer = keys[s["brief"]]["codes"].get(s["code"])
        if not answer:
            raise JudgeError(f"{s['brief']}/{s['code']} is not in the key")
        found = [(k, p) for k in range(1, 100) if (p := read_pass(pass_dir(s, k))) is not None] if s["out"].exists() else []
        usable = [p for _, p in found if p["ok"]]
        problems += [f"{s['brief']}/{s['code']} pass {k}: {p['error']}" for k, p in found if not p["ok"]]
        for p in usable:
            models.update(p.get("models") or [])
        record.append({"brief": s["brief"], "code": s["code"], **answer,
                       "passes": [{"pass": k, **p} for k, p in found]})
        if not usable:
            problems.append(f"{s['brief']}/{s['code']}: no usable pass")
            continue
        result = {
            "brief": s["brief"], "condition": answer["condition"], "run": answer["run"],
            "judge": judge_label or f"llm:{'+'.join(sorted({m for p in usable for m in p.get('models') or []})) or 'unknown'} "
                                    "(claude -p, blind, read-only)",
            "judge_passes": len(usable),
            "scores": {c: mean_of([p["scores"][c] for p in usable]) for c in CRITERIA},
            "spread": {c: max(p["scores"][c] for p in usable) - min(p["scores"][c] for p in usable) for c in CRITERIA},
            "integrity": {"invented_claims": max(p["invented_claims"] for p in usable)},
            "blockers": sorted({b for p in usable for b in p["blockers"]}),
        }
        target = out_dir / s["brief"] / f"{answer['condition']}-{answer['run']}.json"
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    out_dir.mkdir(parents=True, exist_ok=True)
    (passes_file or out_dir.parent / "judge-passes.json").write_text(json.dumps(record, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    costs = [p["cost_usd"] for r in record for p in r["passes"] if isinstance(p.get("cost_usd"), (int, float))]
    print(f"{len(record)} sites, {len(costs)} passes, {money(sum(costs))} in all.", file=out)
    for line in problems:
        print(f"  {line}", file=out)
    return {"sites": len(record), "passes": len(costs), "cost_usd": round(sum(costs), 2), "problems": problems}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="command", required=True)
    r = sub.add_parser("run", help="run the judge passes that have not run yet")
    r.add_argument("root", type=Path)
    r.add_argument("--passes", type=int, default=2, help="passes per site (default 2; the README asks for at least two)")
    r.add_argument("--model", default=DEFAULT_MODEL, help="judge model (default: %(default)s)")
    r.add_argument("--max-budget-usd", type=float, default=DEFAULT_BUDGET_USD, help="cap per pass (default: %(default)s)")
    r.add_argument("--docker", default=DEFAULT_IMAGE, help="image with claude in it (default: %(default)s)")
    r.add_argument("--env-file", type=Path, help="file holding CLAUDE_CODE_OAUTH_TOKEN=... or ANTHROPIC_API_KEY=...")
    r.add_argument("--jobs", type=int, default=1)
    r.add_argument("--limit", type=int, help="run at most this many passes")
    r.add_argument("--timeout-min", type=float, default=DEFAULT_TIMEOUT_MIN)
    r.add_argument("--dry-run", action="store_true", help="print the commands; spend nothing")
    c = sub.add_parser("collect", help="unblind, average the passes, and write aggregate.py result files")
    c.add_argument("root", type=Path)
    c.add_argument("--out", type=Path, required=True)
    c.add_argument("--judge", help="judge label for the result files (default: the models the passes used)")
    c.add_argument("--passes-file", type=Path, help="where every pass and its reasons go (default: judge-passes.json "
                   "beside --out)")
    args = ap.parse_args(argv)
    try:
        if args.command == "run":
            if args.passes < 1:
                ap.error("--passes must be 1 or more")
            run(args.root, args.passes, args.model, args.max_budget_usd, args.docker, args.env_file, args.jobs,
                args.limit, args.dry_run, args.timeout_min)
        else:
            summary = collect(args.root, args.out, args.judge, args.passes_file)
            return 1 if summary["problems"] else 0
    except (JudgeError, RunError) as exc:
        sys.exit(f"error: {exc}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
