#!/usr/bin/env python3
"""The facts evals/pilots/plan-b/README.md states, checked against the recorded data. Offline.

As with test_plan_a.py: if a change to evals/convergence.py makes one of these fail, regenerate the recorded report and
update the page; do not edit the test to fit the old numbers.
"""
import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import convergence as cv  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
BATCH = ROOT / "evals" / "pilots" / "plan-b"
PLAN_A = ROOT / "evals" / "pilots" / "plan-a"


def load_items(batch: Path) -> list[dict]:
    items = [json.loads(p.read_text(encoding="utf-8")) for p in sorted((batch / "convergence" / "fingerprints").glob("*.json"))]
    popular = cv.load_popular()
    for item in items:
        item["fingerprint"] = cv.fingerprint(item["raw"], popular)
    return items


ITEMS = load_items(BATCH)


def fps(condition: str, brief: str | None = None, items: list[dict] = ITEMS) -> list[dict]:
    return [i["fingerprint"] for i in items if i["condition"] == condition and (brief is None or i["brief"] == brief)]


def reports(condition: str) -> list[tuple[Path, str]]:
    return [(p, p.read_text(encoding="utf-8").lower()) for p in sorted((BATCH / "reports").glob(f"*/{condition}-*.md"))]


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

    def test_the_plan_records_the_snapshot_and_its_base(self):
        plan = json.loads((BATCH / "plan.json").read_text(encoding="utf-8"))
        self.assertRegex(plan["skill_commit"], r"^[0-9a-f]{40}$")
        self.assertRegex(plan["skill_base_commit"], r"^[0-9a-f]{40}$")
        self.assertNotEqual(plan["skill_commit"], plan["skill_base_commit"])


class StatedFacts(unittest.TestCase):
    def test_besley_with_geologica_is_gone_and_young_serif_took_its_place(self):
        pairs = [(fp["display"], fp["text"]) for fp in fps("with-skill")]
        self.assertNotIn(("Besley", "Geologica"), pairs)
        young = [i for i in ITEMS if i["condition"] == "with-skill" and i["fingerprint"]["display"] == "Young Serif"]
        self.assertEqual(len(young), 4)
        self.assertEqual(len({i["brief"] for i in young}), 2)
        self.assertEqual(len({i["fingerprint"]["text"] for i in young}), 3)  # chosen with different text faces

    def test_plan_a_had_besley_three_times(self):
        a = load_items(PLAN_A)
        self.assertEqual(sum((fp["display"], fp["text"]) == ("Besley", "Geologica") for fp in fps("with-skill", items=a)), 3)

    def test_display_fonts(self):
        self.assertEqual(len({fp["display"] for fp in fps("with-skill")}), 5)
        self.assertEqual(len({fp["display"] for fp in fps("baseline")}), 2)
        for fp in fps("baseline"):
            self.assertEqual((fp["display_tier"], fp["text_tier"]), ("system", "system"), fp["title"])
        for brief in ("docs-product", "local-business", "studio-portfolio"):
            base = {fp["display"] for fp in fps("baseline", brief)}
            self.assertFalse({fp["display"] for fp in fps("with-skill", brief)} & base, brief)

    def test_sticky_split(self):
        def count(cond, items=ITEMS):
            return sum("section:split-sticky" in fp["sequence"] for fp in fps(cond, items=items))
        self.assertEqual((count("with-skill"), count("baseline")), (6, 1))
        self.assertEqual(count("with-skill", load_items(PLAN_A)), 7)
        worst = max(fps("with-skill"), key=lambda fp: fp["sequence"].count("section:split-sticky"))
        self.assertEqual(worst["sequence"].count("section:split-sticky"), 4)  # the docs build, four in a row

    def test_accents(self):
        def in_band(cond, brief):
            return sum(fp["accent"] is not None and fp["accent"]["default_band"] is not None for fp in fps(cond, brief))
        self.assertEqual((in_band("baseline", "studio-portfolio"), in_band("with-skill", "studio-portfolio")), (3, 0))
        studio = fps("with-skill", "studio-portfolio")
        self.assertTrue(all(fp["ground"]["lightness"] < 0.3 for fp in studio))
        self.assertTrue(all(116 <= fp["accent"]["hue"] <= 141 for fp in studio), [fp["accent"]["hue"] for fp in studio])

    def test_costs(self):
        rows = json.loads((BATCH / "runs.json").read_text(encoding="utf-8"))
        self.assertEqual({r["status"] for r in rows}, {"ok"})
        total = {c: round(sum(r["cost_usd"] for r in rows if r["condition"] == c), 2) for c in ("baseline", "with-skill")}
        self.assertEqual(total, {"baseline": 1.53, "with-skill": 2.87})

    def test_checker_findings(self):
        flagged = {"baseline": 0, "with-skill": 0}
        overflow = 0
        for path in (BATCH / "site-checks").glob("*/*.json"):
            checks = json.loads(path.read_text(encoding="utf-8"))["checks"]
            if any(c["status"] != "pass" for c in checks):
                flagged[path.stem.rsplit("-", 1)[0]] += 1
            overflow += any(c["id"].startswith("overflow") and c["status"] == "fail" for c in checks)
        self.assertEqual(flagged, {"baseline": 5, "with-skill": 0})
        self.assertEqual(overflow, 1)

    def test_research_was_attempted_everywhere_but_shallow(self):
        texts = reports("with-skill")
        self.assertEqual(len(texts), 9)
        for path, text in texts:
            self.assertRegex(text, r"fetch|inspected|research", path)  # every builder says what research it did
        self.assertEqual(sum("| reference" in t for _, t in texts), 7)  # two say what they fetched was too thin for a table
        self.assertEqual(sum(bool(__import__("re").search(r"siteinspire|minimal\.gallery", t)) for _, t in texts), 5)
        self.assertEqual(sum("inspected these three with `analyze_site.py`" in t for _, t in texts), 1)

    def test_every_studio_build_uses_the_oak_motif(self):
        for path in sorted((BATCH / "reports" / "studio-portfolio").glob("*.md")):
            self.assertRegex(path.read_text(encoding="utf-8").lower(), r"growth rings?|tree[- ]rings?|trunk|bark|hollow oak", path.name)


if __name__ == "__main__":
    unittest.main()
