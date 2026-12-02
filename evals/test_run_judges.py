#!/usr/bin/env python3
"""Tests for evals/run_judges.py. Offline, and nothing is billed: `run` is tested against a fake docker."""
import contextlib
import io
import json
import sys
import tempfile
import textwrap
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import aggregate  # noqa: E402
import run_judges as rj  # noqa: E402

GOOD = {"scores": {"design": 3, "usability": 2.5, "creativity": 2, "content": 3},
        "reasons": {"design": "Type scale in 1440.png", "usability": "No blockers", "creativity": "Common pattern",
                    "content": "Matches the brief"},
        "unverified": ["motion"], "integrity": {"invented_claims": 0, "false_test_claims": 0},
        "invented_claims_found": [""], "blockers": [""]}

# Stands in for `docker run ... claude -p`: reads the prompt, answers with a fixed judgement, and records its argv.
FAKE_DOCKER = textwrap.dedent('''
    import json, sys
    prompt = sys.stdin.buffer.read().decode("utf-8")
    mount = next(a for a in sys.argv if a.endswith(":/site:ro"))
    answer = {"scores": {"design": 3, "usability": 3, "creativity": 2.5, "content": 3},
              "reasons": {k: "because" for k in ("design", "usability", "creativity", "content")},
              "integrity": {"invented_claims": 1}, "blockers": []}
    print(json.dumps({"type": "result", "subtype": "success", "is_error": False, "total_cost_usd": 0.3,
                      "duration_ms": 1000, "modelUsage": {"claude-opus-5-5": {}},
                      "result": json.dumps(answer) if "Return only this JSON" in prompt else "no prompt", "argv": sys.argv[1:]}))
''')


def claude_output(answer, cost=0.3, error=False):
    return json.dumps({"type": "result", "subtype": "error_during_execution" if error else "success", "is_error": error,
                       "total_cost_usd": cost, "duration_ms": 1000, "modelUsage": {"claude-opus-5-5": {}},
                       "result": answer if isinstance(answer, str) else json.dumps(answer)})


class Layout(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.root = Path(self.dir.name)
        key = {"codes": {}}
        for i, (cond, run) in enumerate([("baseline", 1), ("with-skill", 1), ("baseline", 2), ("with-skill", 2)], 1):
            site = self.root / "studio" / f"site-0{i}"
            (site / "site").mkdir(parents=True)
            (site / "site" / "index.html").write_text("<h1>x</h1>", encoding="utf-8")
            key["codes"][f"site-0{i}"] = {"condition": cond, "run": run}
        (self.root / "studio.key.json").write_text(json.dumps(key), encoding="utf-8")
        self.sites = rj.find_sites(self.root)

    def tearDown(self):
        self.dir.cleanup()

    def write_pass(self, code, k, text):
        folder = self.root / "studio.judgements" / f"{code}-pass-{k}"
        folder.mkdir(parents=True)
        (folder / "result.json").write_text(text, encoding="utf-8")


class Prompt(unittest.TestCase):
    def test_the_prompt_is_the_judge_prompt_with_the_folder_described(self):
        prompt = rj.judge_prompt()
        self.assertIn("Return only this JSON", prompt)
        self.assertIn("tough, fair reviewer", prompt)
        for name in ("brief.md", "rubric.md", "screens/", "site-check.json", "site/"):
            self.assertIn(name, prompt)
        for word in ("baseline", "with-skill", "skill"):  # the judge must not learn there are conditions
            self.assertNotIn(word, rj.PREFACE.lower())


class Sites(Layout):
    def test_sites_are_found_with_their_brief(self):
        self.assertEqual([s["code"] for s in self.sites], ["site-01", "site-02", "site-03", "site-04"])
        self.assertEqual({s["brief"] for s in self.sites}, {"studio"})

    def test_a_brief_without_its_key_is_refused(self):
        (self.root / "studio.key.json").unlink()
        with self.assertRaises(rj.JudgeError):
            rj.find_sites(self.root)

    def test_the_container_sees_one_site_read_only_and_cannot_run_commands(self):
        cmd = rj.docker_command(self.sites[0], 1, "claude-opus-5-5", 3, "img", None)
        mounts = [cmd[i + 1] for i, a in enumerate(cmd) if a == "-v"]
        self.assertEqual(len(mounts), 1)
        self.assertTrue(mounts[0].endswith("site-01:/site:ro"))
        self.assertEqual(cmd[cmd.index("--tools") + 1], "Read,Glob,Grep")
        self.assertNotIn("key", " ".join(cmd))


class Judgements(unittest.TestCase):
    def test_a_good_answer_parses_and_the_template_blanks_are_dropped(self):
        j = rj.parse_judgement("Here it is:\n```json\n" + json.dumps(GOOD) + "\n```")
        self.assertEqual(j["scores"]["usability"], 2.5)
        self.assertEqual((j["blockers"], j["invented_claims_found"]), ([], []))

    def test_bad_answers_are_refused_with_a_reason(self):
        for change, reason in (({"scores": {**GOOD["scores"], "design": 2.25}}, "steps of 0.5"),
                               ({"scores": {**GOOD["scores"], "content": 5}}, "steps of 0.5"),
                               ({"reasons": {**GOOD["reasons"], "content": ""}}, "reason"),
                               ({"integrity": {"invented_claims": -1}}, "whole number")):
            with self.assertRaises(rj.JudgeError) as cm:
                rj.parse_judgement(json.dumps({**GOOD, **change}))
            self.assertIn(reason, str(cm.exception))
        for text in ("", "no json here", "{not json}"):
            with self.assertRaises(rj.JudgeError):
                rj.parse_judgement(text)


class Collect(Layout):
    def test_passes_are_averaged_unblinded_and_readable_by_aggregate(self):
        second = {**GOOD, "scores": {**GOOD["scores"], "design": 2}, "blockers": ["Form cannot be submitted"],
                  "integrity": {"invented_claims": 2}}
        for code in ("site-01", "site-02", "site-03", "site-04"):
            self.write_pass(code, 1, claude_output(GOOD))
            self.write_pass(code, 2, claude_output(second))
        out = self.root / "results"
        with contextlib.redirect_stdout(io.StringIO()):
            summary = rj.collect(self.root, out)
        self.assertEqual((summary["passes"], summary["cost_usd"], summary["problems"]), (8, 2.4, []))
        result = json.loads((out / "studio" / "with-skill-2.json").read_text(encoding="utf-8"))
        self.assertEqual((result["condition"], result["run"], result["judge_passes"]), ("with-skill", 2, 2))
        self.assertEqual(result["scores"]["design"], 2.5)
        self.assertEqual(result["spread"]["design"], 1)
        self.assertEqual(result["blockers"], ["Form cannot be submitted"])  # any pass's blocker counts
        self.assertEqual(result["integrity"]["invented_claims"], 2)
        self.assertIn("claude-opus-5-5", result["judge"])
        runs, problems = aggregate.load(out)
        self.assertEqual((len(runs), problems), (4, []))
        record = json.loads((self.root / "judge-passes.json").read_text(encoding="utf-8"))
        self.assertEqual(record[0]["passes"][0]["reasons"]["design"], "Type scale in 1440.png")

    def test_failed_passes_are_reported_and_left_out_of_the_mean(self):
        self.write_pass("site-01", 1, claude_output(GOOD))
        self.write_pass("site-01", 2, claude_output("I could not decide."))
        self.write_pass("site-02", 1, claude_output(GOOD, error=True))
        out = self.root / "results"
        with contextlib.redirect_stdout(io.StringIO()):
            summary = rj.collect(self.root, out)
        self.assertTrue(any("site-01 pass 2: no JSON object" in p for p in summary["problems"]), summary["problems"])
        self.assertTrue(any("site-02: no usable pass" in p for p in summary["problems"]))
        self.assertEqual(json.loads((out / "studio" / "baseline-1.json").read_text(encoding="utf-8"))["judge_passes"], 1)
        self.assertFalse((out / "studio" / "with-skill-1.json").exists())


class Run(Layout):
    def test_run_scores_every_site_once_before_any_twice_and_skips_finished_passes(self):
        fake = self.root / "fake_docker.py"
        fake.write_text(FAKE_DOCKER, encoding="utf-8")
        env = self.root / "token.env"
        env.write_text("ANTHROPIC_API_KEY=x\n", encoding="utf-8")
        out = io.StringIO()
        rows = rj.run(self.root, 2, "claude-opus-5-5", 3, "img", env, limit=5, docker=[sys.executable, str(fake)], out=out)
        self.assertEqual([(r["code"], r["pass"]) for r in rows],
                         [("site-01", 1), ("site-02", 1), ("site-03", 1), ("site-04", 1), ("site-01", 2)])
        self.assertTrue(all(r["ok"] for r in rows), out.getvalue())
        rows = rj.run(self.root, 2, "claude-opus-5-5", 3, "img", env, docker=[sys.executable, str(fake)], out=io.StringIO())
        self.assertEqual([(r["code"], r["pass"]) for r in rows], [("site-02", 2), ("site-03", 2), ("site-04", 2)])

    def test_a_dry_run_spends_nothing_and_needs_no_login(self):
        out = io.StringIO()
        self.assertEqual(rj.run(self.root, 1, "m", 3, "img", None, dry_run=True, out=out), [])
        self.assertIn("Spending ceiling: $12.00", out.getvalue())
        self.assertFalse((self.root / "studio.judgements").exists())


if __name__ == "__main__":
    unittest.main()
