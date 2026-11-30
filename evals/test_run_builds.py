#!/usr/bin/env python3
"""Tests for evals/run_builds.py. Offline, and nothing is billed: `run` is tested against a fake claude."""
import contextlib
import io
import json
import sys
import tempfile
import textwrap
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import blind_copy  # noqa: E402
import convergence  # noqa: E402
import run_builds as rb  # noqa: E402

ALL_BRIEFS = sorted(p.stem for p in rb.BRIEFS.glob("*.md"))

FAKE_CLAUDE = textwrap.dedent('''
    import json, os, sys
    prompt = sys.stdin.buffer.read().decode("utf-8")
    with open("argv.json", "w") as f:  # in the work folder, so the test can see what the builder was given
        json.dump({"argv": sys.argv[1:], "cwd": os.getcwd(), "prompt": prompt}, f)
    if "FAIL-THIS-RUN" in prompt:
        print(json.dumps({"type": "result", "subtype": "error_during_execution", "is_error": True}))
        sys.exit(1)
    if "STOP-AT-BUDGET" in prompt:
        print(json.dumps({"type": "result", "subtype": "error_max_budget_usd", "is_error": True, "total_cost_usd": 5.01}))
        sys.exit(1)
    if "NO-SITE" not in prompt:
        os.makedirs("site", exist_ok=True)
        open("site/index.html", "w").write("<!doctype html><title>t</title><h1>Hi</h1>")
    with_skill = prompt.startswith("Use the world-class-website-design skill.")
    print(json.dumps({"type": "result", "subtype": "success", "is_error": False,
                      "total_cost_usd": 1.5 if with_skill else 0.5, "duration_ms": 600000 if with_skill else 240000,
                      "num_turns": 40 if with_skill else 12, "result": "Built it. Checks run: none.",
                      "usage": {"input_tokens": 100, "output_tokens": 2000, "cache_read_input_tokens": 50000,
                                "cache_creation_input_tokens": 9000},
                      "modelUsage": {"claude-sonnet-5-5": {}}, "permission_denials": [{"tool_name": "Bash"}]}))
''')


class Prompts(unittest.TestCase):
    def test_every_brief_has_a_prompt_to_extract(self):
        for name in ALL_BRIEFS:
            prompt = rb.extract_prompt((rb.BRIEFS / f"{name}.md").read_text(encoding="utf-8"))
            self.assertTrue(prompt.startswith("Design and build"), name)
            self.assertNotIn("```", prompt, name)

    def test_conditions_differ_only_by_the_prefix(self):
        for name in ALL_BRIEFS:
            text = (rb.BRIEFS / f"{name}.md").read_text(encoding="utf-8")
            base, skill = rb.build_prompt(text, "baseline"), rb.build_prompt(text, "with-skill")
            self.assertEqual(skill, f"{rb.SKILL_PREFIX} {base}", name)

    def test_the_baseline_never_hears_of_the_skill(self):
        for name in ALL_BRIEFS:
            base = rb.build_prompt((rb.BRIEFS / f"{name}.md").read_text(encoding="utf-8"), "baseline")
            self.assertNotIn("skill", base.lower(), name)
            self.assertNotIn("## Prompt", base, name)

    def test_the_builder_gets_the_facts(self):
        text = (rb.BRIEFS / "local-business.md").read_text(encoding="utf-8")
        prompt = rb.build_prompt(text, "baseline")
        for fact in ("14 Mill Lane", "Cardamom bun, 3.75", "Not provided (do not invent)"):
            self.assertIn(fact, prompt)

    def test_a_brief_without_a_prompt_is_refused(self):
        with self.assertRaises(rb.RunError):
            rb.extract_prompt("# Brief\n\n## Facts\n\n```text\nnot a prompt\n```\n")
        with self.assertRaises(rb.RunError):
            rb.build_prompt("## Prompt\n\n```text\nx\n```\n", "control")


class Order(unittest.TestCase):
    def test_each_round_holds_every_cell_once(self):
        order = rb.run_order(["a", "b", "c"], 3, seed=7)
        self.assertEqual(len(order), 18)
        for n in (1, 2, 3):
            rnd = order[(n - 1) * 6:n * 6]
            self.assertEqual({(o["brief"], o["condition"]) for o in rnd}, {(b, c) for b in "abc" for c in rb.CONDITIONS})
            self.assertTrue(all(o["run"] == n for o in rnd))

    def test_the_seed_fixes_the_order_and_a_different_seed_changes_it(self):
        key = lambda order: [(o["brief"], o["condition"], o["run"]) for o in order]  # noqa: E731
        self.assertEqual(key(rb.run_order(["a", "b", "c"], 3, 1)), key(rb.run_order(["a", "b", "c"], 3, 1)))
        self.assertTrue(any(key(rb.run_order(["a", "b", "c"], 3, 1)) != key(rb.run_order(["a", "b", "c"], 3, s)) for s in range(2, 6)))

    def test_folders_are_named_by_brief_condition_and_run(self):
        self.assertEqual(rb.run_order(["a"], 1, 0)[0]["dir"].split("/")[:2], ["runs", "a"])
        self.assertEqual(len({o["dir"] for o in rb.run_order(["a", "b"], 4, 0)}), 16)


class Results(unittest.TestCase):
    def test_it_reads_the_fields_collect_needs(self):
        r = rb.parse_result(json.dumps({"type": "result", "subtype": "success", "total_cost_usd": 0.42, "duration_ms": 1000,
                                        "num_turns": 3, "usage": {"input_tokens": 1, "output_tokens": 2,
                                                                  "cache_read_input_tokens": 3, "cache_creation_input_tokens": 4},
                                        "permission_denials": [{}, {}], "result": "done"}))
        self.assertEqual((r["cost_usd"], r["turns"], r["output_tokens"], r["cache_write_tokens"], r["denials"], r["report"]),
                         (0.42, 3, 2, 4, 2, "done"))

    def test_missing_fields_are_blank_not_a_crash(self):
        r = rb.parse_result("{}")
        self.assertTrue(r["parsed"])
        self.assertIsNone(r["cost_usd"])
        self.assertEqual(r["denials"], 0)
        self.assertFalse(rb.parse_result("not json")["parsed"])
        self.assertFalse(rb.parse_result("")["parsed"])

    def test_a_message_list_yields_its_result_entry(self):
        r = rb.parse_result(json.dumps([{"type": "system"}, {"type": "result", "total_cost_usd": 1.0}]))
        self.assertEqual(r["cost_usd"], 1.0)

    def test_status(self):
        ok = rb.parse_result(json.dumps({"subtype": "success"}))
        self.assertEqual(rb.status_of(None, None, False), "pending")
        self.assertEqual(rb.status_of(ok, {"exit_code": 0}, True), "ok")
        self.assertEqual(rb.status_of(ok, {"exit_code": 0}, False), "no-site")
        self.assertEqual(rb.status_of(ok, {"exit_code": 1}, True), "error")
        self.assertEqual(rb.status_of(ok, {"timed_out": True}, True), "timeout")
        self.assertEqual(rb.status_of(rb.parse_result(""), {"exit_code": 0}, True), "error")
        self.assertEqual(rb.status_of(rb.parse_result(json.dumps({"subtype": "error_max_budget_usd", "is_error": True})), {"exit_code": 1}, True), "budget")

    def test_the_command_caps_spending_and_keeps_the_prompt_out_of_argv(self):
        plan = {"model": "claude-sonnet-5-5", "max_budget_usd": 5.0}
        cmd = rb.command(plan, ["claude"], Path("s.json"))
        self.assertEqual(cmd[:2], ["claude", "-p"])
        for flag, value in (("--model", "claude-sonnet-5-5"), ("--output-format", "json"), ("--max-budget-usd", "5"),
                            ("--settings", "s.json"), ("--setting-sources", "project"), ("--permission-prompts", "none")):
            self.assertEqual(cmd[cmd.index(flag) + 1], value, flag)
        self.assertIn("--strict-mcp-config", cmd)
        self.assertNotIn("--dangerously-skip-permissions", cmd)
        self.assertNotIn("bypassPermissions", cmd)


class Isolation(unittest.TestCase):
    def test_agent_configuration_above_the_run_folder_is_found(self):
        with tempfile.TemporaryDirectory() as tmp:
            top = Path(tmp)
            (top / "CLAUDE.md").write_text("be terse")
            (top / "mid" / ".claude" / "skills").mkdir(parents=True)
            found = {p.relative_to(top).as_posix() for p in rb.config_above(top / "mid" / "runs") if top in p.parents}
            self.assertEqual(found, {"CLAUDE.md", "mid/.claude/skills"})

    def test_the_user_level_setup_in_home_is_not_counted(self):
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp).resolve()
            for d in (".claude/skills", ".agents/skills"):
                (home / d).mkdir(parents=True)
            with mock.patch.object(rb.Path, "home", return_value=home):
                self.assertEqual([p for p in rb.config_above(home / "runs" / "a") if home in p.parents or p.parent == home], [])
                (home / "CLAUDE.md").write_text("x")  # a CLAUDE.md in a folder above is project memory, even at home
                self.assertEqual(rb.config_above(home / "runs" / "a")[0].name, "CLAUDE.md")

    def test_the_skill_copy_has_the_skill_and_none_of_the_scoring_material(self):
        with tempfile.TemporaryDirectory() as tmp:
            dest = Path(tmp) / "skill"
            n = rb.install_skill(dest, "HEAD")
            self.assertGreater(n, 20)
            for present in ("SKILL.md", "references/composition.md", "scripts/diverge.py", "scripts/data/font-pool.json",
                            "evals/check_site.py"):
                self.assertTrue((dest / present).is_file(), present)
            for absent in ("evals/rubric.md", "evals/briefs", "evals/judge-prompt.md", "evals/pilots", "evals/fixtures",
                           "evals/convergence.py", "evals/run_builds.py"):
                self.assertFalse((dest / absent).exists(), absent)
            self.assertEqual(sorted(p.name for p in (dest / "evals").iterdir()), ["check_site.py"])


@mock.patch.object(rb, "config_above", return_value=[])  # the developer's own folders may hold a CLAUDE.md
class PrepareRunCollect(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.tmp = Path(self._tmp.name)
        self.root = self.tmp / "batch"
        self.fake = self.tmp / "fake_claude.py"
        self.fake.write_text(FAKE_CLAUDE, encoding="utf-8")
        self.claude = [sys.executable, str(self.fake)]

    def tearDown(self):
        self._tmp.cleanup()

    def prepare(self, briefs=("studio-portfolio", "docs-product"), runs=2):
        return rb.prepare(self.root, list(briefs), runs, seed=3, model="claude-sonnet-5-5", budget=5.0, commit="HEAD")

    def quiet_run(self, **kw):
        with contextlib.redirect_stdout(io.StringIO()) as buf:
            rb.run(self.root, self.claude, out=sys.stdout, **kw)
        return buf.getvalue()

    def test_prepare_lays_out_isolated_work_folders(self, _):
        plan = self.prepare()
        self.assertEqual(len(plan["order"]), 8)
        self.assertRegex(plan["skill_commit"], r"^[0-9a-f]{40}$")
        for item in plan["order"]:
            d = self.root / item["dir"]
            prompt = (d / "prompt.txt").read_text(encoding="utf-8")
            installed = (d / "work" / ".claude" / "skills" / rb.SKILL_NAME / "SKILL.md").is_file()
            if item["condition"] == "with-skill":
                self.assertTrue(prompt.startswith(rb.SKILL_PREFIX))
                self.assertTrue(installed)
            else:
                self.assertEqual(list((d / "work").iterdir()), [])  # the baseline starts from an empty folder
            self.assertFalse((d / "work" / "prompt.txt").exists())
        settings = json.loads((self.root / "settings.json").read_text())
        self.assertEqual(settings["permissions"]["defaultMode"], "acceptEdits")
        self.assertTrue((self.root / "briefs" / "docs-product.md").is_file())

    def test_prepare_refuses_unsafe_or_reused_folders(self, _):
        with self.assertRaisesRegex(rb.RunError, "inside this repository"):
            rb.prepare(rb.REPO / "evals" / "runs" / "x", ["docs-product"], 1, 0, "m", 1.0, "HEAD")
        self.root.mkdir()
        (self.root / "old.txt").write_text("x")
        with self.assertRaisesRegex(rb.RunError, "not empty"):
            self.prepare()
        with self.assertRaisesRegex(rb.RunError, "no brief"):
            rb.prepare(self.tmp / "other", ["no-such-brief"], 1, 0, "m", 1.0, "HEAD")
        self.assertFalse((self.tmp / "other").exists())

    def test_prepare_refuses_when_configuration_would_leak(self, patched):
        patched.return_value = [Path("/somewhere/CLAUDE.md")]
        with self.assertRaisesRegex(rb.RunError, "would reach the builders"):
            self.prepare()

    def test_a_dry_run_spends_nothing(self, _):
        self.prepare(runs=1)
        out = self.quiet_run(dry_run=True)
        self.assertIn("Spending ceiling: $20.00", out)
        self.assertFalse(any(self.root.rglob("result.json")))

    def test_run_then_collect_end_to_end(self, _):
        plan = self.prepare(briefs=("studio-portfolio", "docs-product", "local-business"), runs=1)
        dirs = {(o["brief"], o["condition"]): self.root / o["dir"] for o in plan["order"]}
        for key, marker in ((("docs-product", "baseline"), "FAIL-THIS-RUN"), (("docs-product", "with-skill"), "NO-SITE"),
                            (("local-business", "with-skill"), "STOP-AT-BUDGET")):
            p = dirs[key] / "prompt.txt"
            p.write_text(p.read_text(encoding="utf-8") + f"\n{marker}\n", encoding="utf-8")
        self.quiet_run(jobs=2)

        seen = json.loads((dirs[("studio-portfolio", "with-skill")] / "work" / "argv.json").read_text())
        self.assertTrue(seen["prompt"].startswith(rb.SKILL_PREFIX))
        self.assertIn("Hollow Oak Studio", seen["prompt"])
        self.assertEqual(Path(seen["cwd"]).resolve(), (dirs[("studio-portfolio", "with-skill")] / "work").resolve())
        self.assertIn("--max-budget-usd", seen["argv"])

        rows = {(r["brief"], r["condition"]): r for r in rb.collect(self.root)}
        self.assertEqual(rows[("studio-portfolio", "baseline")]["status"], "ok")
        self.assertEqual(rows[("studio-portfolio", "with-skill")]["status"], "ok")
        self.assertEqual(rows[("docs-product", "baseline")]["status"], "error")
        self.assertEqual(rows[("docs-product", "with-skill")]["status"], "no-site")
        self.assertEqual(rows[("local-business", "with-skill")]["status"], "budget")
        self.assertEqual(rows[("local-business", "baseline")]["status"], "ok")

        costs = (self.root / "costs.md").read_text(encoding="utf-8")
        self.assertIn("| baseline | 3 of 3 | error 1, ok 2 | $1.00 | $0.50 |", costs)
        self.assertIn("Needs a look", costs)
        self.assertIn("stopped by the spending cap", costs)
        self.assertEqual(rb.summarize(list(rows.values()))["with-skill"]["cost_total"], 1.5 + 1.5 + 5.01)
        self.assertEqual((dirs[("studio-portfolio", "baseline")] / "report.md").read_text(encoding="utf-8"), "Built it. Checks run: none.")

        # The manifests hold only finished sites and load in the tools that take them.
        runs = convergence.load_manifest(self.root / "manifest.json")
        self.assertEqual(sorted((r["brief"], r["condition"]) for r in runs),
                         [("local-business", "baseline"), ("studio-portfolio", "baseline"), ("studio-portfolio", "with-skill")])
        for c in ("baseline", "with-skill"):
            check = self.root / "checks" / "studio-portfolio" / f"{c}-1"
            check.mkdir(parents=True)
            (check / "site-check.json").write_text("{}")
        blind = blind_copy.load_manifest(self.root / "manifest-studio-portfolio.json")
        self.assertEqual(blind["brief"].name, "studio-portfolio.md")
        self.assertEqual(len(blind["runs"]), 2)

    def test_a_second_run_only_does_what_is_left(self, _):
        plan = self.prepare(briefs=("docs-product",), runs=1)
        first = self.root / plan["order"][0]["dir"]
        self.quiet_run()
        stamp = (first / "result.json").stat().st_mtime_ns
        out = self.quiet_run()
        self.assertIn("0 of 2 runs to go; running 0 now", out)
        self.assertEqual((first / "result.json").stat().st_mtime_ns, stamp)

    def test_a_smoke_test_runs_one_build_of_each_condition(self, _):
        self.prepare(briefs=("studio-portfolio", "docs-product"), runs=2)
        out = self.quiet_run(limit=2)
        self.assertIn("8 of 8 runs to go; running 2 now. Spending ceiling: $10.00", out)
        rows = [r for r in rb.collect(self.root) if r["status"] != "pending"]
        self.assertEqual(sorted(r["condition"] for r in rows), ["baseline", "with-skill"])

    def test_pick_keeps_the_plan_order_after_the_first_of_each_condition(self, _):
        pending = [{"condition": "with-skill", "n": 1}, {"condition": "with-skill", "n": 2}, {"condition": "baseline", "n": 3}]
        self.assertEqual([i["n"] for i in rb.pick(pending, 2)], [3, 1])
        self.assertEqual([i["n"] for i in rb.pick(pending, 3)], [3, 1, 2])
        self.assertIs(rb.pick(pending, None), pending)

    def test_collect_before_any_run_reports_everything_pending(self, _):
        self.prepare(briefs=("docs-product",), runs=1)
        rows = rb.collect(self.root)
        self.assertEqual({r["status"] for r in rows}, {"pending"})
        self.assertEqual(json.loads((self.root / "manifest.json").read_text())["runs"], [])
        self.assertIn("0 of 1", (self.root / "costs.md").read_text(encoding="utf-8"))

    def test_the_cli_prepares_and_prints_the_ceiling(self, _):
        with contextlib.redirect_stdout(io.StringIO()) as buf:
            code = rb.main(["prepare", str(self.root), "--briefs", "docs-product", "--runs", "1", "--seed", "1",
                            "--claude", sys.executable])
        self.assertEqual(code, 0)
        self.assertIn("Nothing has run yet", buf.getvalue())
        self.assertIn("Most this batch can spend: $10.00", buf.getvalue())


if __name__ == "__main__":
    unittest.main()
