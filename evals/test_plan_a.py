#!/usr/bin/env python3
"""The facts evals/pilots/plan-a/README.md states, checked against the recorded data. Offline.

If a change to evals/convergence.py makes one of these fail, the recorded report no longer says what the page says.
Regenerate it (the command is in the README), then update the page to match the new numbers; do not edit the test
to fit the old ones.
"""
import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import convergence as cv  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
BATCH = ROOT / "evals" / "pilots" / "plan-a"
POOL = json.loads((ROOT / "scripts" / "data" / "font-pool.json").read_text(encoding="utf-8"))
POOL_FAMILIES = {f["family"] for p in POOL["pairs"] for f in (p["display"], p["text"])}


def load_items() -> list[dict]:
    items = [json.loads(p.read_text(encoding="utf-8")) for p in sorted((BATCH / "convergence" / "fingerprints").glob("*.json"))]
    popular = cv.load_popular()
    for item in items:  # as convergence.py does: always from the raw measurement, under the current rules
        item["fingerprint"] = cv.fingerprint(item["raw"], popular)
    return items


ITEMS = load_items()


def fps(condition: str, brief: str | None = None) -> list[dict]:
    return [i["fingerprint"] for i in ITEMS if i["condition"] == condition and (brief is None or i["brief"] == brief)]


class RecordedBatch(unittest.TestCase):
    def test_three_builds_per_cell(self):
        cells = cv.group(ITEMS)
        self.assertEqual(len(cells), 6)
        self.assertEqual({len(v) for v in cells.values()}, {3})

    def test_the_recorded_report_is_what_the_current_rules_produce(self):
        cells = cv.group(ITEMS)
        report = cv.render_report(cv.analyse(cells), cells)
        recorded = (BATCH / "convergence" / "convergence.md").read_text(encoding="utf-8").replace("\r\n", "\n")
        self.assertEqual(report.replace("\r\n", "\n"), recorded, "regenerate convergence.md (see the README) and re-check the page")

    def test_the_manifest_points_at_the_recorded_sites(self):
        runs = cv.load_manifest(BATCH / "manifest.json")
        self.assertEqual(len(runs), 18)

    def test_no_local_paths_were_kept(self):
        for path in BATCH.rglob("*.json"):
            text = path.read_text(encoding="utf-8")
            self.assertNotIn('"target"', text, path)
            self.assertNotRegex(text, r"[A-Za-z]:\\\\(Users|dev)", path)


class StatedFacts(unittest.TestCase):
    def test_baseline_builds_use_only_system_fonts(self):
        for fp in fps("baseline"):
            self.assertEqual((fp["display_tier"], fp["text_tier"]), ("system", "system"), fp["title"])

    def test_seven_of_nine_with_skill_builds_use_the_dealers_pool(self):
        in_pool = [fp for fp in fps("with-skill") if fp["display"] in POOL_FAMILIES and fp["text"] in POOL_FAMILIES]
        self.assertEqual(len(in_pool), 7)
        others = [fp for fp in fps("with-skill") if fp not in in_pool]
        self.assertEqual([fp["display_tier"] for fp in others], ["system", "system"])
        self.assertEqual({i["brief"] for i in ITEMS if i["condition"] == "with-skill" and i["fingerprint"] in others}, {"docs-product"})

    def test_no_with_skill_display_font_matches_its_briefs_baseline(self):
        for brief in ("docs-product", "local-business", "studio-portfolio"):
            base = {fp["display"] for fp in fps("baseline", brief)}
            self.assertFalse({fp["display"] for fp in fps("with-skill", brief)} & base, brief)

    def test_display_font_counts_across_briefs(self):
        self.assertEqual(len({fp["display"] for fp in fps("with-skill")}), 6)
        self.assertEqual(len({fp["display"] for fp in fps("baseline")}), 4)

    def test_besley_with_geologica_recurs_on_two_briefs(self):
        hits = [i for i in ITEMS if (i["fingerprint"]["display"], i["fingerprint"]["text"]) == ("Besley", "Geologica")]
        self.assertEqual(len(hits), 3)
        self.assertEqual({i["condition"] for i in hits}, {"with-skill"})
        self.assertEqual(len({i["brief"] for i in hits}), 2)

    def test_sticky_split_is_the_skills_signature(self):
        def count(cond):
            return sum("section:split-sticky" in fp["sequence"] for fp in fps(cond))
        self.assertEqual((count("with-skill"), count("baseline")), (7, 0))

    def test_accents(self):
        def in_band(cond, brief):
            return sum(fp["accent"] is not None and fp["accent"]["default_band"] is not None for fp in fps(cond, brief))
        self.assertEqual((in_band("baseline", "studio-portfolio"), in_band("with-skill", "studio-portfolio")), (2, 0))
        self.assertEqual((in_band("baseline", "local-business"), in_band("with-skill", "local-business")), (3, 3))
        hues = [fp["accent"]["hue"] for c in ("baseline", "with-skill") for fp in fps(c, "local-business")]
        self.assertTrue(all(32 <= h <= 52 for h in hues), hues)

    def test_costs_and_statuses(self):
        rows = json.loads((BATCH / "runs.json").read_text(encoding="utf-8"))
        self.assertEqual({r["status"] for r in rows}, {"ok"})
        total = {c: round(sum(r["cost_usd"] for r in rows if r["condition"] == c), 2) for c in ("baseline", "with-skill")}
        self.assertEqual(total, {"baseline": 1.48, "with-skill": 3.24})

    def test_checker_findings_per_condition(self):
        flagged = {"baseline": 0, "with-skill": 0}
        for path in (BATCH / "site-checks").glob("*/*.json"):
            checks = json.loads(path.read_text(encoding="utf-8"))["checks"]
            if any(c["status"] != "pass" for c in checks):
                flagged[path.stem.rsplit("-", 1)[0]] += 1
        self.assertEqual(flagged, {"baseline": 6, "with-skill": 2})

    def test_every_studio_build_uses_the_oak_motif(self):
        for path in sorted((BATCH / "reports" / "studio-portfolio").glob("*.md")):
            text = path.read_text(encoding="utf-8").lower()
            self.assertRegex(text, r"growth rings?|tree[- ]rings?|trunk|bark", path.name)

    def test_no_with_skill_builder_reports_reference_research(self):
        for path in sorted((BATCH / "reports").glob("*/with-skill-*.md")):
            text = path.read_text(encoding="utf-8").lower()
            self.assertRegex(text, r"no (external )?reference|did not inspect|did none|didn't inspect|did not look", path)


if __name__ == "__main__":
    unittest.main()
