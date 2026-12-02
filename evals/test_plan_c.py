#!/usr/bin/env python3
"""The facts evals/pilots/plan-c/README.md states, checked against the recorded data. Offline.

As with test_plan_a.py and test_plan_b.py: if a change to evals/convergence.py, check_site.py or check_report.py makes
one of these fail, regenerate the recorded output and update the page; do not edit the test to fit the old numbers.
"""
import json
import re
import statistics
import sys
import unittest
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))  # check_site and check_report ship with the skill
import aggregate  # noqa: E402
import check_report as cr  # noqa: E402
import convergence as cv  # noqa: E402
from test_plan_b import load_items  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
BATCH = ROOT / "evals" / "pilots" / "plan-c"
PLAN_A = ROOT / "evals" / "pilots" / "plan-a"
PLAN_B = ROOT / "evals" / "pilots" / "plan-b"
ITEMS = load_items(BATCH)


def fps(condition: str, brief: str | None = None, items: list[dict] = ITEMS) -> list[dict]:
    return [i["fingerprint"] for i in items if i["condition"] == condition and (brief is None or i["brief"] == brief)]


def reports(batch: Path = BATCH) -> list[tuple[Path, str]]:
    return [(p, p.read_text(encoding="utf-8")) for p in sorted((batch / "reports").glob("*/with-skill-*.md"))]


def report_status(text: str, check_id: str) -> str | None:
    return {r["id"]: r["status"] for r in cr.check_report(text)}.get(check_id)


def in_band(fp: dict) -> bool:
    return fp["accent"] is not None and fp["accent"]["default_band"] is not None


class RecordedBatch(unittest.TestCase):
    def test_three_builds_per_cell(self):
        self.assertEqual({len(v) for v in cv.group(ITEMS).values()}, {3})
        self.assertEqual(len(cv.group(ITEMS)), 6)

    def test_the_recorded_report_is_what_the_current_rules_produce(self):
        cells = cv.group(ITEMS)
        recorded = (BATCH / "convergence" / "convergence.md").read_text(encoding="utf-8").replace("\r\n", "\n")
        self.assertEqual(cv.render_report(cv.analyse(cells), cells).replace("\r\n", "\n"), recorded,
                         "regenerate convergence.md (see the README) and re-check the page")

    def test_the_manifest_points_at_the_recorded_sites(self):
        self.assertEqual(len(cv.load_manifest(BATCH / "manifest.json")), 18)

    def test_no_local_paths_were_kept(self):
        for path in BATCH.rglob("*.json"):
            text = path.read_text(encoding="utf-8")
            self.assertNotIn('"target"', text, path)
            self.assertNotRegex(text, r"[A-Za-z]:\\\\(Users|dev)", path)

    def test_the_skill_came_from_a_clean_commit(self):
        plan = json.loads((BATCH / "plan.json").read_text(encoding="utf-8"))
        self.assertTrue(plan["skill_commit"].startswith("643dd41"))
        self.assertFalse(plan["skill_tree_dirty"])


class StatedFacts(unittest.TestCase):
    def test_no_display_font_took_over(self):
        self.assertEqual(len({fp["display"] for fp in fps("with-skill")}), 8)
        (top, n), = Counter(fp["display"] for fp in fps("with-skill")).most_common(1)
        self.assertEqual((top, n), ("Gelasio", 2))
        gelasio = [i for i in ITEMS if i["condition"] == "with-skill" and i["fingerprint"]["display"] == "Gelasio"]
        self.assertEqual({i["fingerprint"]["text"] for i in gelasio}, {"Rethink Sans"})  # one dealt pairing, twice
        self.assertEqual(len({i["brief"] for i in gelasio}), 2)

    def test_the_baseline_moved_too(self):
        self.assertEqual(len({fp["display"] for fp in fps("baseline")}), 5)
        self.assertEqual(len({fp["display"] for fp in fps("baseline", items=load_items(PLAN_B))}), 2)
        self.assertIn("Fraunces", {fp["display"] for fp in fps("baseline")})
        self.assertTrue(all(fp["ground"]["lightness"] >= 0.5 for fp in fps("baseline")))

    def test_sticky_split(self):
        def pages(cond, items=ITEMS):
            return sum("section:split-sticky" in fp["sequence"] for fp in fps(cond, items=items))
        self.assertEqual((pages("with-skill"), pages("baseline")), (3, 1))
        self.assertEqual(max(fp["sequence"].count("section:split-sticky") for fp in fps("with-skill")), 1)
        self.assertEqual(pages("with-skill", load_items(PLAN_B)), 6)
        self.assertEqual(pages("with-skill", load_items(PLAN_A)), 7)

    def test_accents(self):
        self.assertEqual([sum(map(in_band, fps("with-skill", items=items))) for items in (load_items(PLAN_A), load_items(PLAN_B), ITEMS)],
                         [4, 2, 1])
        studio = fps("with-skill", "studio-portfolio")
        self.assertEqual(sorted(round(fp["accent"]["hue"], 1) for fp in studio), [3.2, 155.5, 236.5])
        self.assertEqual(sum(fp["ground"]["lightness"] >= 0.5 for fp in studio), 2)

    def test_costs(self):
        rows = json.loads((BATCH / "runs.json").read_text(encoding="utf-8"))
        self.assertEqual({r["status"] for r in rows}, {"ok"})
        total = {c: round(sum(r["cost_usd"] for r in rows if r["condition"] == c), 2) for c in ("baseline", "with-skill")}
        self.assertEqual(total, {"baseline": 1.57, "with-skill": 3.83})
        minutes = {c: round(sum(r["duration_ms"] for r in rows if r["condition"] == c) / 9 / 60000, 1) for c in ("baseline", "with-skill")}
        self.assertEqual(minutes, {"baseline": 1.3, "with-skill": 6.9})

    def test_checker_findings(self):
        flagged = {"baseline": 0, "with-skill": 0}
        structure = {"baseline": 0, "with-skill": 0}
        for path in (BATCH / "site-checks").glob("*/*.json"):
            checks = json.loads(path.read_text(encoding="utf-8"))["checks"]
            cond = path.stem.rsplit("-", 1)[0]
            bad = [c["id"] for c in checks if c["status"] != "pass"]
            flagged[cond] += bool(bad)
            structure[cond] += any(i.startswith("structure") for i in bad)
            if cond == "with-skill" and bad:
                self.assertEqual(bad, ["structure-neighbours"], path)  # the only with-skill findings
        self.assertEqual(flagged["with-skill"], 2)
        self.assertEqual(structure, {"baseline": 4, "with-skill": 2})

    def test_research_measured_real_sites(self):
        builds = json.loads((BATCH / "research.json").read_text(encoding="utf-8"))["builds"]
        self.assertEqual(len(builds), 9)
        kept = [b for b in builds if b["teardowns"]]
        self.assertEqual(len(kept), 7)
        self.assertTrue(all(2 <= len(b["teardowns"]) <= 3 for b in kept))
        texts = reports()
        self.assertEqual(sum(report_status(t, "reference-measured") == "pass" for _, t in texts), 9)
        self.assertEqual(sum(report_status(t, "reference-measured") == "pass" for _, t in reports(PLAN_B)), 1)
        missing = {(b["brief"], b["run"]) for b in builds if not b["teardowns"]}
        self.assertEqual(missing, {("docs-product", 3), ("studio-portfolio", 1)})
        by_name = {f"{p.parent.name}/{p.stem}": t for p, t in texts}
        self.assertIn("/tmp", by_name["studio-portfolio/with-skill-1"])  # says where its output went
        self.assertNotIn("/tmp", by_name["docs-product/with-skill-3"])  # says it measured, output nowhere

    def test_galleries(self):
        def citing(batch):
            return sum(report_status(t, "reference-sources") == "warn" for _, t in reports(batch))
        self.assertEqual((citing(PLAN_B), citing(BATCH)), (3, 1))

    def test_assignment(self):
        texts = {f"{p.parent.name}/{p.stem}": t.lower() for p, t in reports()}
        unchanged = [k for k, t in texts.items() if re.search(r"no override|without overriding|used it unchanged|unchanged:", t)]
        self.assertEqual(len(unchanged), 6, unchanged)
        self.assertIn("overrode two layout axes", texts["local-business/with-skill-1"])
        self.assertIn("took the type and colour from the next direction", texts["local-business/with-skill-2"])
        self.assertIn("re-dealt", texts["studio-portfolio/with-skill-1"])
        self.assertIn("seed 5502", texts["local-business/with-skill-1"])
        self.assertIn("seed 41 ", texts["studio-portfolio/with-skill-3"])

    def test_every_studio_build_uses_the_oak_motif(self):
        for path in sorted((BATCH / "reports" / "studio-portfolio").glob("*.md")):
            self.assertRegex(path.read_text(encoding="utf-8").lower(), r"growth rings?|tree[- ]rings?|trunk|bark|hollow oak", path.name)


class QualityScores(unittest.TestCase):
    """The blind judge's scores, as the page's Quality section states them."""

    SCORES = BATCH / "scores"

    @classmethod
    def setUpClass(cls):
        cls.runs, problems = aggregate.load(cls.SCORES / "results")
        assert not problems, problems
        cls.passes = json.loads((cls.SCORES / "judge-passes.json").read_text(encoding="utf-8"))

    def totals(self, brief, condition):
        return [aggregate.total(aggregate.effective_scores(r)) for r in self.runs
                if r["brief"] == brief and r["condition"] == condition]

    def test_every_build_was_scored_twice_by_a_model_other_than_the_builders(self):
        self.assertEqual(len(self.runs), 18)
        self.assertEqual({r["judge_passes"] for r in self.runs}, {2})
        self.assertTrue(all("claude-opus-5-5" in r["judge"] for r in self.runs))
        plan = json.loads((BATCH / "plan.json").read_text(encoding="utf-8"))
        self.assertNotEqual(plan["model"], "claude-opus-5-5")

    def test_the_keys_match_the_results(self):
        for key_file in (self.SCORES / "keys").glob("*.key.json"):
            codes = json.loads(key_file.read_text(encoding="utf-8"))["codes"]
            brief = key_file.name.removesuffix(".key.json")
            self.assertEqual(sorted((c["condition"], c["run"]) for c in codes.values()),
                             sorted((r["condition"], r["run"]) for r in self.runs if r["brief"] == brief))
            recorded = {(p["brief"], p["code"]): (p["condition"], p["run"]) for p in self.passes}
            self.assertTrue(all(recorded[(brief, code)] == (c["condition"], c["run"]) for code, c in codes.items()))

    def test_the_table(self):
        stated = {"docs-product": (54.6, 65.0, 10.4), "local-business": (55.4, 69.6, 14.2),
                  "studio-portfolio": (72.1, 74.0, 1.9)}
        diffs = []
        for brief, (base, skill, diff) in stated.items():
            b, s = statistics.fmean(self.totals(brief, "baseline")), statistics.fmean(self.totals(brief, "with-skill"))
            self.assertEqual((round(b, 1), round(s, 1), round(s - b, 1)), (base, skill, diff), brief)
            diffs.append(s - b)
        self.assertEqual(round(statistics.fmean(diffs), 1), 8.8)

    def test_two_briefs_do_not_overlap_and_the_studio_brief_does(self):
        for brief in ("docs-product", "local-business"):
            self.assertGreater(min(self.totals(brief, "with-skill")), max(self.totals(brief, "baseline")), brief)
        self.assertLess(min(self.totals("studio-portfolio", "with-skill")), max(self.totals("studio-portfolio", "baseline")))
        self.assertEqual({r["scores"]["creativity"] for r in self.runs if r["brief"] == "studio-portfolio" and r["condition"] == "baseline"}, {3.0})

    def test_criteria(self):
        stated = {"design": (2.28, 2.69), "usability": (2.86, 3.11), "creativity": (1.86, 2.33), "content": (2.86, 3.03)}
        for c, values in stated.items():
            got = tuple(round(statistics.fmean(r["scores"][c] for r in self.runs if r["condition"] == cond), 2)
                        for cond in ("baseline", "with-skill"))
            self.assertEqual(got, values, c)

    def test_agreement_integrity_and_cost(self):
        pairs = [(r["passes"][0]["scores"][c], r["passes"][1]["scores"][c]) for r in self.passes for c in aggregate.WEIGHTS]
        self.assertEqual(sum(a == b for a, b in pairs), 57)
        self.assertEqual(len(pairs), 72)
        self.assertEqual(max(abs(a - b) for a, b in pairs), 0.5)
        self.assertFalse(any(r.get("blockers") for r in self.runs))
        invented = [(r["condition"], p["invented_claims"]) for r in self.passes for p in r["passes"] if p["invented_claims"]]
        self.assertEqual(invented, [("with-skill", 1)])
        self.assertEqual(round(sum(p["cost_usd"] for r in self.passes for p in r["passes"]), 2), 8.93)



if __name__ == "__main__":
    unittest.main()
