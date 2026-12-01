#!/usr/bin/env python3
"""Tests for scripts/refresh_font_pool.py and for the checked-in scripts/data/font-pool.json. Offline."""
import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import refresh_font_pool as rf  # noqa: E402

DATA = Path(__file__).resolve().parent / "data"
SOURCE = json.loads((DATA / "font-pairs-source.json").read_text(encoding="utf-8"))
POOL = json.loads((DATA / "font-pool.json").read_text(encoding="utf-8"))
POPULAR = json.loads((DATA / "popular-fonts.json").read_text(encoding="utf-8"))


def family(name, popularity, category="Sans Serif", subsets=("latin",), axes=(), fonts=("400", "700")):
    return {"family": name, "popularity": popularity, "category": category, "subsets": ["menu", *subsets],
            "axes": [{"tag": t} for t in axes], "fonts": {f: {} for f in fonts}}


def fake_metadata(*families):
    return {"familyMetadataList": list(families)}


FAKE = fake_metadata(family("Alpha", 1), family("Beta", 2), family("Gamma Serif", 150, "Serif", axes=("wght",), fonts=("400", "400i")),
                     family("Delta Arabic", 300, subsets=("latin", "arabic")), family("Epsilon", 400))
DIRS = {rf.normalize(n): "ofl" for n in ("Alpha", "Beta", "Gamma Serif", "Delta Arabic", "Epsilon")}


def source(*pairs, annotation=()):
    return {"pairs": list(pairs), "annotation": list(annotation)}


def pair(id_, display, text, scripts=None, feel=("calm",)):
    p = {"id": id_, "display": display, "text": text, "feel": list(feel), "suits": "anything"}
    if scripts:
        p["scripts"] = scripts
    return p


class PureLogic(unittest.TestCase):
    def test_directory_names_drop_everything_but_letters_and_digits(self):
        self.assertEqual(rf.normalize("IBM Plex Sans Arabic"), "ibmplexsansarabic")
        self.assertEqual(rf.normalize("Atkinson Hyperlegible Next"), "atkinsonhyperlegiblenext")
        self.assertEqual(rf.normalize("Bodoni Moda"), "bodonimoda")

    def test_rank_one_is_the_most_popular(self):
        ranks = rf.rank_families(FAKE["familyMetadataList"])
        self.assertEqual((ranks["Alpha"], ranks["Beta"], ranks["Epsilon"]), (1, 2, 5))

    def test_common_is_decided_by_the_cutoff(self):
        pool = rf.build_pool(source(pair("a", "Alpha", "Gamma Serif"), pair("b", "Gamma Serif", "Epsilon")), FAKE, DIRS, today="2000-01-01")
        by_id = {p["id"]: p for p in pool["pairs"]}
        self.assertTrue(by_id["a"]["common"])      # Alpha is rank 1, inside the cutoff in a catalogue this small
        self.assertTrue(by_id["b"]["common"])      # every family here is inside the top hundred
        self.assertEqual(pool["common_rank_cutoff"], rf.COMMON_RANK)
        self.assertEqual(pool["catalogue_size"], 5)

    def test_facts_come_from_the_metadata(self):
        pool = rf.build_pool(source(pair("g", "Gamma Serif", "Gamma Serif")), FAKE, DIRS)
        g = pool["pairs"][0]
        self.assertTrue(g["single_family"])
        self.assertEqual(g["display"]["category"], "Serif")
        self.assertTrue(g["display"]["variable"])
        self.assertEqual(g["display"]["axes"], ["wght"])
        self.assertTrue(g["display"]["has_italic"])
        self.assertNotIn("menu", g["display"]["subsets"])
        self.assertEqual(g["display"]["license_dir"], "ofl")

    def test_a_family_that_does_not_exist_is_an_error(self):
        with self.assertRaisesRegex(rf.PoolError, "not in the Google Fonts catalogue"):
            rf.build_pool(source(pair("x", "Nonexistent", "Alpha")), FAKE, DIRS)

    def test_a_family_with_no_license_directory_is_an_error(self):
        dirs = {k: v for k, v in DIRS.items() if k != rf.normalize("Beta")}
        with self.assertRaisesRegex(rf.PoolError, "license is unknown"):
            rf.build_pool(source(pair("x", "Alpha", "Beta")), FAKE, dirs)

    def test_claiming_arabic_without_covering_it_is_an_error(self):
        with self.assertRaisesRegex(rf.PoolError, "does not cover it"):
            rf.build_pool(source(pair("x", "Alpha", "Delta Arabic", scripts=["latin", "arabic"])), FAKE, DIRS)
        ok = rf.build_pool(source(pair("x", "Delta Arabic", "Delta Arabic", scripts=["latin", "arabic"])), FAKE, DIRS)
        self.assertEqual(ok["pairs"][0]["scripts"], ["latin", "arabic"])

    def test_duplicate_ids_missing_keys_and_empty_feel_are_errors(self):
        with self.assertRaisesRegex(rf.PoolError, "duplicate"):
            rf.build_pool(source(pair("x", "Alpha", "Beta"), pair("x", "Beta", "Alpha")), FAKE, DIRS)
        with self.assertRaisesRegex(rf.PoolError, "missing"):
            rf.build_pool(source({"id": "x", "display": "Alpha"}), FAKE, DIRS)
        with self.assertRaisesRegex(rf.PoolError, "no feel"):
            rf.build_pool(source(pair("x", "Alpha", "Beta", feel=())), FAKE, DIRS)

    def test_annotation_faces_are_verified_too(self):
        with self.assertRaises(rf.PoolError):
            rf.build_pool(source(pair("x", "Alpha", "Beta"), annotation=["Nonexistent"]), FAKE, DIRS)
        self.assertEqual(rf.build_pool(source(pair("x", "Alpha", "Beta"), annotation=["Epsilon"]), FAKE, DIRS)["annotation"][0]["family"], "Epsilon")

    def test_the_comparison_ignores_the_date(self):
        a = rf.build_pool(source(pair("x", "Alpha", "Beta")), FAKE, DIRS, today="2000-01-01")
        b = rf.build_pool(source(pair("x", "Alpha", "Beta")), FAKE, DIRS, today="2030-06-06")
        self.assertNotEqual(a, b)
        self.assertEqual(rf.comparable(a), rf.comparable(b))


class PopularList(unittest.TestCase):
    def test_it_lists_the_most_popular_families_in_rank_order(self):
        meta = fake_metadata(*[family(f"F{i}", 100 - i) for i in range(10)])  # F9 is the most popular
        out = rf.build_popular(meta, count=3, today="2000-01-01")
        self.assertEqual([(f["family"], f["rank"]) for f in out["families"]], [("F9", 1), ("F8", 2), ("F7", 3)])
        self.assertEqual(out["catalogue_size"], 10)
        self.assertEqual(out["common_rank_cutoff"], rf.COMMON_RANK)

    def test_a_short_catalogue_returns_what_it_has(self):
        self.assertEqual(len(rf.build_popular(fake_metadata(family("A", 1), family("B", 2)), count=50)["families"]), 2)

    def test_the_comparison_ignores_the_date(self):
        meta = fake_metadata(family("A", 1))
        self.assertEqual(rf.comparable(rf.build_popular(meta, today="2000-01-01")), rf.comparable(rf.build_popular(meta, today="2031-01-01")))


class CheckedInPopularList(unittest.TestCase):
    def test_ranks_run_from_one_without_gaps(self):
        self.assertEqual([f["rank"] for f in POPULAR["families"]], list(range(1, len(POPULAR["families"]) + 1)))
        self.assertEqual(len(POPULAR["families"]), rf.POPULAR_COUNT)

    def test_it_agrees_with_the_pool_about_rank(self):
        ranks = {f["family"]: f["rank"] for f in POPULAR["families"]}
        faces = [f for p in POOL["pairs"] for f in (p["display"], p["text"])] + POOL["annotation"]
        shared = [f for f in faces if f["family"] in ranks]
        self.assertTrue(shared)
        for f in shared:
            self.assertEqual(ranks[f["family"]], f["rank"], f["family"])
        for f in faces:  # a pool face inside the popular list must not be missing from it by accident
            if f["rank"] <= rf.POPULAR_COUNT:
                self.assertIn(f["family"], ranks, f["family"])

    def test_it_holds_the_tier_the_pilot_builds_converged_on(self):
        ranks = {f["family"]: f["rank"] for f in POPULAR["families"]}
        for name in ("Fraunces", "Instrument Sans", "Caveat", "Geist"):
            self.assertIn(name, ranks)
            self.assertIsInstance(ranks[name], int)
        self.assertLessEqual(max(ranks[n] for n in ("Fraunces", "Instrument Sans", "Caveat")), rf.POPULAR_COUNT)


class CheckedInPool(unittest.TestCase):
    def test_the_pool_holds_exactly_the_curated_pairs(self):
        self.assertEqual([p["id"] for p in POOL["pairs"]], [p["id"] for p in SOURCE["pairs"]])
        for raw, built in zip(SOURCE["pairs"], POOL["pairs"]):
            self.assertEqual((built["display"]["family"], built["text"]["family"]), (raw["display"], raw["text"]))
            self.assertEqual(built["feel"], raw["feel"])
        self.assertEqual([a["family"] for a in POOL["annotation"]], SOURCE["annotation"])

    def test_every_face_carries_verified_facts(self):
        faces = [f for p in POOL["pairs"] for f in (p["display"], p["text"])] + POOL["annotation"]
        for f in faces:
            self.assertIn(f["license_dir"], rf.LICENSE_DIRS, f["family"])
            self.assertIsInstance(f["rank"], int, f["family"])
            self.assertIn("latin", f["subsets"], f["family"])
            self.assertEqual(f["common"], f["rank"] <= POOL["common_rank_cutoff"], f["family"])
            self.assertEqual(f["variable"], bool(f["axes"]), f["family"])

    def test_script_claims_match_the_verified_coverage(self):
        for p in POOL["pairs"]:
            for script in p["scripts"]:
                for face in (p["display"], p["text"]):
                    self.assertIn(script, face["subsets"], f"{p['id']}: {face['family']} lacks {script}")
        self.assertEqual({p["id"] for p in POOL["pairs"] if "arabic" in p["scripts"]} >= {"elmessiri-almarai"}, True)

    def test_a_pair_is_common_when_either_face_is(self):
        for p in POOL["pairs"]:
            self.assertEqual(p["common"], p["display"]["common"] or p["text"]["common"], p["id"])

    def test_the_pool_is_wide_enough_to_deal_from(self):
        self.assertGreaterEqual(sum(not p["common"] for p in POOL["pairs"] if p["scripts"] == ["latin"]), 15)
        self.assertGreaterEqual(sum(not p["common"] for p in POOL["pairs"] if "arabic" in p["scripts"]), 4)
        self.assertGreaterEqual(len({t for p in POOL["pairs"] for t in p["feel"]}), 8)

    def test_every_tone_has_enough_pairings_to_vary(self):
        # Plan A: "craft" was carried by one eligible pairing and "warm" by three, so builds that named them were dealt
        # the same faces. Every tone a Latin brief can ask for needs several pairings outside the common tier.
        eligible = [p for p in POOL["pairs"] if p["scripts"] == ["latin"] and not p["common"]]
        for tag in sorted({t for p in eligible for t in p["feel"]}):
            carriers = [p["id"] for p in eligible if tag in p["feel"]]
            self.assertGreaterEqual(len(carriers), 5, f"{tag}: {carriers}")

    def test_it_records_where_the_facts_came_from(self):
        self.assertIn("fonts.google.com/metadata", POOL["sources"]["metadata"])
        self.assertIn("google/fonts", POOL["sources"]["licenses"])
        self.assertRegex(POOL["generated"], r"^\d{4}-\d{2}-\d{2}$")


if __name__ == "__main__":
    unittest.main()
