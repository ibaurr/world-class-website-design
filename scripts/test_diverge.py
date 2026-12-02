#!/usr/bin/env python3
"""Tests for scripts/diverge.py. Offline: no browser and no network.

The palette tests are property tests: they sweep modes, grounds, chroma levels, and hues and require the
documented contrast floors to hold for every palette the generator is willing to produce.
"""
import contextlib
import copy
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import diverge as dv  # noqa: E402
from test_composition import PATTERNS as DOC_PATTERNS, github_anchor  # noqa: E402

POOL, PATTERNS = dv.load_data()
PAIR_BY_ID = {p["id"]: p for p in POOL["pairs"]}
COMMON_IDS = {p["id"] for p in POOL["pairs"] if p["common"]}
SEEDS = range(120)


def channels(hex_colour):
    return [int(hex_colour[i:i + 2], 16) for i in (1, 3, 5)]


class ColourMaths(unittest.TestCase):
    def test_black_and_white(self):
        self.assertEqual(dv.to_hex(1, 0, 0)[0], "#ffffff")
        self.assertEqual(dv.to_hex(0, 0, 0)[0], "#000000")

    def test_the_srgb_primaries_come_back_from_their_oklch_values(self):
        for (L, C, h), expected in (((0.62796, 0.25768, 29.23), (255, 0, 0)), ((0.86644, 0.29483, 142.495), (0, 255, 0)),
                                    ((0.45201, 0.31321, 264.052), (0, 0, 255))):
            got = channels(dv.to_hex(L, C, h)[0])
            for g, e in zip(got, expected):
                self.assertAlmostEqual(g, e, delta=3, msg=f"{(L, C, h)} gave {got}")

    def test_out_of_gamut_colours_lose_chroma_instead_of_clipping_hue(self):
        value, used = dv.to_hex(0.9, 0.4, 150)
        self.assertLess(used, 0.4)
        self.assertRegex(value, r"^#[0-9a-f]{6}$")

    def test_contrast_matches_known_values(self):
        self.assertAlmostEqual(dv.contrast("#000000", "#ffffff"), 21.0, places=2)
        self.assertAlmostEqual(dv.contrast("#777777", "#ffffff"), 4.48, places=2)
        self.assertAlmostEqual(dv.contrast("#ffffff", "#777777"), dv.contrast("#777777", "#ffffff"))

    def test_default_hue_bands(self):
        self.assertIn("peach", dv.default_band(40))
        self.assertIn("indigo", dv.default_band(280))
        self.assertIsNone(dv.default_band(190))
        self.assertIsNone(dv.default_band(350))


class PaletteFloors(unittest.TestCase):
    def test_every_palette_the_generator_makes_meets_the_floors(self):
        made = skipped = 0
        for mode in ("light", "dark"):
            for ground in dv.GROUNDS:
                for level in dv.CHROMA_LEVELS:
                    for hue in range(0, 360, 12):
                        try:
                            p = dv.make_palette(mode, hue, level, ground)
                        except dv.DealError:
                            skipped += 1
                            continue
                        made += 1
                        r = p["roles"]
                        where = f"{mode}/{ground}/{level}/hue {hue}"
                        # The numbers are written out on purpose: they are the documented guarantee, so a test that read
                        # them from the module would pass when someone lowered the bar.
                        self.assertGreaterEqual(dv.contrast(r["ink"], r["bg"]), 12.0, where)
                        self.assertGreaterEqual(dv.contrast(r["ink-muted"], r["bg"]), 4.5, where)
                        self.assertGreaterEqual(dv.contrast(r["ink-muted"], r["surface"]), 4.5, where)
                        self.assertGreaterEqual(dv.contrast(r["accent"], r["bg"]), 4.5, where)
                        self.assertGreaterEqual(dv.contrast(r["accent"], r["surface"]), 4.5, where)
                        self.assertGreaterEqual(dv.contrast(r["on-accent"], r["accent"]), 4.5, where)
                        self.assertGreaterEqual(dv.contrast(r["line-strong"], r["bg"]), 3.0, where)
                        for value in r.values():
                            self.assertRegex(value, r"^#[0-9a-f]{6}$")
        self.assertGreater(made, 150, "the sweep must exercise many palettes or it proves nothing")
        self.assertGreater(skipped, 0, "some hue and mode combinations are expected to be refused")

    def test_the_reported_contrast_numbers_are_the_measured_ones(self):
        p = dv.make_palette("dark", 190, "muted", "cool paper")
        r = p["roles"]
        self.assertEqual(p["contrast"]["ink on bg"], round(dv.contrast(r["ink"], r["bg"]), 2))
        self.assertEqual(p["contrast"]["accent on bg"], round(dv.contrast(r["accent"], r["bg"]), 2))

    def test_a_yellow_accent_on_a_light_ground_is_refused_but_works_on_dark(self):
        with self.assertRaises(dv.DealError):
            dv.make_palette("light", 100, "muted", "neutral")
        self.assertEqual(dv.make_palette("dark", 100, "muted", "neutral")["mode"], "dark")

    def test_the_documented_floors_are_the_ones_the_module_enforces(self):
        self.assertEqual(dv.FLOORS, {"ink": 12.0, "muted": 4.5, "accent": 4.5, "on_accent": 4.5, "line_strong": 3.0})

    def test_ordinary_hue_families_stay_clear_of_the_default_bands_even_with_jitter(self):
        for name, centre in dv.HUE_FAMILIES:
            for offset in (-dv.HUE_JITTER, 0, dv.HUE_JITTER):
                self.assertIsNone(dv.default_band((centre + offset) % 360), f"{name} at {centre}{offset:+}")

    def test_the_default_families_are_inside_the_bands_even_with_jitter(self):
        for name, centre in dv.DEFAULT_FAMILIES:
            for offset in (-dv.HUE_JITTER, 0, dv.HUE_JITTER):
                self.assertIsNotNone(dv.default_band((centre + offset) % 360), f"{name} at {centre}{offset:+}")

    def test_the_ground_hue_follows_the_accent_when_tinted(self):
        a, b = dv.make_palette("light", 190, "muted", "tinted"), dv.make_palette("light", 350, "muted", "tinted")
        self.assertNotEqual(a["roles"]["bg"], b["roles"]["bg"])


class Dealing(unittest.TestCase):
    def deal(self, seed, **kw):
        return dv.deal(seed, **kw)

    def test_the_same_seed_gives_the_same_deal(self):
        self.assertEqual(json.dumps(self.deal(5, tones=["calm"])), json.dumps(self.deal(5, tones=["calm"])))

    def test_different_seeds_give_different_deals(self):
        firsts = {self.deal(s)["directions"][0]["pair"]["id"] for s in range(10)}
        self.assertGreaterEqual(len(firsts), 4)

    def test_directions_differ_in_type_hue_mode_ground_and_hero(self):
        for seed in SEEDS:
            ds = self.deal(seed)["directions"]
            self.assertEqual(len(ds), 3, seed)
            self.assertEqual(len({d["pair"]["display"]["family"] for d in ds}), 3, f"display fonts repeat at seed {seed}")
            self.assertEqual(len({d["palette"]["hue_family"] for d in ds}), 3, f"hue families repeat at seed {seed}")
            self.assertEqual(len({(d["palette"]["mode"], d["palette"]["ground"]) for d in ds}), 3, f"mode and ground repeat at seed {seed}")
            self.assertEqual(len({d["layout"]["hero"]["id"] for d in ds}), 3, f"heroes repeat at seed {seed}")

    def test_the_default_accent_bands_are_never_dealt_by_default(self):
        for seed in SEEDS:
            for d in self.deal(seed)["directions"]:
                self.assertIsNone(dv.default_band(d["palette"]["accent_hue"]), (seed, d["palette"]["hue_family"]))

    def test_the_default_bands_can_be_asked_for(self):
        hues = {d["palette"]["accent_hue"] for s in SEEDS for d in self.deal(s, allow_common=True)["directions"]}
        self.assertTrue(any(dv.default_band(h) for h in hues))

    def test_common_tier_fonts_are_left_out_unless_asked_for(self):
        for seed in SEEDS:
            for d in self.deal(seed)["directions"]:
                self.assertNotIn(d["pair"]["id"], COMMON_IDS)
        seen = {d["pair"]["id"] for s in SEEDS for d in self.deal(s, allow_common=True)["directions"]}
        self.assertTrue(seen & COMMON_IDS)

    def test_latin_projects_are_not_dealt_arabic_first_pairings(self):
        for seed in SEEDS:
            for d in self.deal(seed)["directions"]:
                self.assertEqual(d["pair"]["scripts"], ["latin"], d["pair"]["id"])

    def test_an_arabic_project_is_dealt_only_pairings_that_cover_arabic(self):
        for seed in range(40):
            for d in self.deal(seed, scripts=["latin", "arabic"])["directions"]:
                self.assertIn("arabic", d["pair"]["scripts"])
                for face in (d["pair"]["display"], d["pair"]["text"]):
                    self.assertIn("arabic", face["subsets"])

    def rate(self, tone, tones):
        hits = total = 0
        for seed in SEEDS:
            result = self.deal(seed, tones=tones)
            for d in result["directions"]:
                total += 1
                hits += tone in d["pair"]["feel"]
        return hits / total

    def test_tones_make_matching_pairings_much_likelier(self):
        self.assertEqual(self.deal(1, tones=["loud"])["notes"], [])
        with_tone, without = self.rate("loud", ["loud"]), self.rate("loud", [])
        self.assertGreater(with_tone, 1.8 * without, f"loud: {with_tone:.2f} with the tone, {without:.2f} without")

    def test_no_pairing_takes_over_a_tone(self):
        # Plan A: with the old weighting, "warm" dealt Besley with Geologica in 21% of directions and it was chosen on
        # two briefs. A tone is a preference; it must not hand the same few faces to every build that names it.
        tags = sorted({t for p in POOL["pairs"] if p["scripts"] == ["latin"] and not p["common"] for t in p["feel"]})
        for tag in tags:
            counts = {}
            for seed in range(200):
                for d in self.deal(seed, tones=[tag])["directions"]:
                    counts[d["pair"]["id"]] = counts.get(d["pair"]["id"], 0) + 1
            top = max(counts, key=counts.get)
            self.assertLessEqual(counts[top] / 600, 0.12, f"{tag}: {top} in {counts[top]} of 600 directions")

    def deal_from(self, pool, seed, tones):
        with mock.patch.object(dv, "load_data", return_value=(pool, PATTERNS)):
            return dv.deal(seed, tones=tones)

    def test_a_tone_with_too_few_matches_says_so_and_still_deals(self):
        pool = copy.deepcopy(POOL)
        next(p for p in pool["pairs"] if p["scripts"] == ["latin"] and not p["common"])["feel"].append("only-one")
        result = self.deal_from(pool, 1, ["only-one"])
        self.assertTrue(any("Only 1 pairing(s) match" in n for n in result["notes"]), result["notes"])
        self.assertEqual(len(result["directions"]), 3)

    def test_a_tone_only_a_common_tier_pairing_carries_reports_zero_matches(self):
        pool = copy.deepcopy(POOL)
        next(p for p in pool["pairs"] if p["common"])["feel"].append("common-only")  # left out by default
        result = self.deal_from(pool, 1, ["common-only"])
        self.assertTrue(any("Only 0 pairing(s) match" in n for n in result["notes"]), result["notes"])
        self.assertEqual(len(result["directions"]), 3)

    def test_sections_never_need_assets_the_project_lacks(self):
        needs_by_id = {p["id"]: set(p["needs"]) for p in PATTERNS["patterns"]}
        for seed in SEEDS:
            for d in self.deal(seed, sections=["gallery", "narrative", "compare", "list"])["directions"]:
                ids = [d["layout"]["hero"]["id"]] + [s["pattern"]["id"] for s in d["layout"]["sections"]]
                for pid in ids:
                    self.assertFalse(needs_by_id[pid], f"{pid} needs {needs_by_id[pid]} but none were declared")

    def test_declared_assets_unlock_their_patterns(self):
        seen = {s["pattern"]["id"] for seed in SEEDS
                for d in self.deal(seed, sections=["gallery", "narrative"], has={"images", "notes"})["directions"]
                for s in d["layout"]["sections"]}
        self.assertIn("offset-gallery", seen)
        self.assertIn("marginalia", seen)

    def test_a_gallery_without_images_gets_the_honest_option(self):
        for seed in range(30):
            for d in self.deal(seed, sections=["gallery"])["directions"]:
                self.assertEqual(d["layout"]["sections"][0]["pattern"]["id"], "specimen-grid")

    def test_no_neighbouring_sections_share_a_pattern_and_each_pattern_fits_its_kind(self):
        for seed in SEEDS:
            for d in self.deal(seed, sections=["list", "narrative", "features", "facts", "cta", "form", "footer"])["directions"]:
                ids = [d["layout"]["hero"]["id"]] + [s["pattern"]["id"] for s in d["layout"]["sections"]]
                for a, b in zip(ids, ids[1:]):
                    self.assertNotEqual(a, b, f"seed {seed}: {ids}")
                for s in d["layout"]["sections"]:
                    self.assertIn(s["kind"], s["pattern"]["suits"])

    def test_a_draw_that_would_dead_end_is_undone_not_failed(self):
        # compare has one pattern that needs no extra asset, and narrative often takes it first; the search must back out.
        for seed in range(400):
            self.assertTrue(self.deal(seed, sections=["narrative", "compare"])["directions"], seed)

    def test_an_unavoidable_repeat_is_allowed_and_reported(self):
        # A kind with exactly one pattern that needs no extra asset, asked for twice in a row.
        single = [k for k in PATTERNS["content_kinds"]
                  if sum(1 for p in PATTERNS["patterns"] if p["kind"] == "section" and k in p["suits"] and not p["needs"]) == 1]
        self.assertTrue(single, "no kind has a single plain pattern; pick another way to force a repeat")
        result = self.deal(2, sections=[single[0], single[0]])
        self.assertTrue(any("share a pattern" in n for n in result["notes"]), result["notes"])

    def test_every_content_kind_can_be_dealt_with_no_optional_assets(self):
        for kind in PATTERNS["content_kinds"]:
            for seed in range(10):
                self.assertTrue(self.deal(seed, sections=[kind])["directions"])

    def test_bad_input_is_refused_with_a_reason(self):
        with self.assertRaises(dv.DealError):
            self.deal(1, sections=["list", "carousel"])
        with self.assertRaises(dv.DealError):
            self.deal(1, has={"photographs"})
        with self.assertRaises(dv.DealError):
            self.deal(1, scripts=["latin", "klingon"])

    def test_the_number_of_directions_is_respected(self):
        for n in (2, 4, 5):
            self.assertEqual(len(self.deal(3, n=n)["directions"]), n)


class Assignment(unittest.TestCase):
    """The seed picks the direction to build, so the model's taste does not (Plan B: one display face in 4 of 9 builds)."""

    def test_the_assignment_is_one_of_the_directions_and_repeats_with_the_seed(self):
        for n in (2, 3, 5):
            for seed in range(40):
                result = dv.deal(seed, n=n)
                self.assertIn(result["assigned"], range(len(result["directions"])))
                self.assertEqual(dv.deal(seed, n=n)["assigned"], result["assigned"])

    def test_every_direction_is_assigned_about_as_often(self):
        counts = [0, 0, 0]
        for seed in range(600):
            counts[dv.deal(seed)["assigned"]] += 1
        for c in counts:
            self.assertTrue(150 <= c <= 250, counts)

    def test_the_assignment_does_not_change_what_a_seed_deals(self):
        # It is drawn after everything else. Seed 7 dealt Host Grotesk alone first before assignment existed.
        self.assertEqual(dv.deal(7)["directions"][0]["pair"]["display"]["family"], "Host Grotesk")

    def test_the_markdown_names_one_assigned_direction_and_the_override_rule(self):
        for seed in range(20):
            result = dv.deal(seed)
            md = dv.render_markdown(result)
            letter = chr(65 + result["assigned"])
            self.assertEqual(md.count("(assigned)"), 1)
            self.assertIn(f"## Direction {letter} (assigned)", md)
            self.assertIn(f"**Build Direction {letter}.**", md)
            self.assertIn('"I prefer"', md)
            self.assertIn(f"that Direction {letter} was assigned", md)


class Output(unittest.TestCase):
    def setUp(self):
        self.result = dv.deal(11, tones=["calm", "literary"], sections=["list", "facts", "cta", "footer"])
        self.md = dv.render_markdown(self.result)

    def test_markdown_carries_the_seed_the_palettes_and_the_defaults_warning(self):
        self.assertIn("seed 11", self.md)
        for letter in "ABC":
            self.assertIn(f"## Direction {letter}", self.md)
        self.assertEqual(self.md.count("```css"), 3)
        self.assertIn("--color-accent:", self.md)
        self.assertIn("## Obvious defaults to rule out", self.md)
        self.assertIn("Fraunces", self.md)

    def test_a_dark_palette_is_not_described_as_paper(self):
        for seed in range(60):
            for d in dv.deal(seed)["directions"]:
                line = next(l for l in dv.render_markdown({**dv.deal(seed), "directions": [d]}).splitlines() if l.startswith("**Colour.**"))
                if d["palette"]["mode"] == "dark":
                    self.assertNotIn("paper", line, line)

    def test_markdown_is_plain_enough_for_a_legacy_console(self):
        self.md.encode("cp1252")

    def test_the_composition_links_point_at_real_headings(self):
        anchors = {github_anchor(f"{v['name']} (`{k}`)") for k, v in DOC_PATTERNS.items()}
        for p in PATTERNS["patterns"]:
            self.assertIn(dv.anchor(p).split("#", 1)[1], anchors, p["id"])

    def test_cli_markdown_and_json(self):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            self.assertEqual(dv.main(["--seed", "3", "--tone", "loud", "--no-log"]), 0)
        self.assertIn("Direction A", out.getvalue())
        self.assertNotIn("recorded in", out.getvalue())
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            self.assertEqual(dv.main(["--seed", "3", "--json", "--no-log"]), 0)
        data = json.loads(out.getvalue())
        self.assertEqual(data["seed"], 3)
        self.assertEqual(len(data["directions"]), 3)
        self.assertIn(data["assigned"], (0, 1, 2))

    def test_cli_rejects_a_bad_count_and_bad_sections(self):
        with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
            dv.main(["--n", "9", "--no-log"])
        with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
            dv.main(["--sections", "list,carousel", "--no-log"])


class DrawLog(unittest.TestCase):
    """Plan C: two builders passed seeds of their own. The seed is not the builder's to choose, and every draw is kept."""

    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.log = Path(self.dir.name) / "deals.jsonl"

    def tearDown(self):
        self.dir.cleanup()

    def run_cli(self, *args: str) -> str:
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            self.assertEqual(dv.main([*args, "--log", str(self.log)]), 0)
        return out.getvalue()

    def test_every_draw_is_appended_with_what_it_dealt(self):
        first = self.run_cli("--tone", "calm")
        second = self.run_cli("--json")
        entries = dv.read_log(self.log)
        self.assertEqual([e["draw"] for e in entries], [1, 2])
        self.assertEqual(entries[0]["tones"], ["calm"])
        self.assertFalse(any(e["repeat"] for e in entries))
        self.assertIn(f"seed {entries[0]['seed']}", first)
        self.assertIn("Draw 1, recorded in", first)
        self.assertIn(f"## Direction {entries[0]['assigned']} (assigned)", first)
        data = json.loads(second)
        self.assertEqual((data["seed"], data["draw"]), (entries[1]["seed"], 2))
        self.assertEqual(entries[1]["directions"][0].split(" / ")[0], data["directions"][0]["pair"]["display"]["family"])

    def test_a_seed_of_the_builders_own_is_refused(self):
        with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as cm:
            self.run_cli("--seed", "5502")
        self.assertIn("Leave --seed out", str(cm.exception.code))
        self.assertFalse(self.log.exists())  # a refused draw is not logged

    def test_a_logged_seed_repeats_its_draw_and_the_repeat_is_logged(self):
        self.run_cli("--tone", "warm")
        seed = dv.read_log(self.log)[0]["seed"]
        again = json.loads(self.run_cli("--seed", str(seed), "--tone", "warm", "--json"))
        entries = dv.read_log(self.log)
        self.assertEqual(len(entries), 2)
        self.assertTrue(entries[1]["repeat"])
        self.assertEqual(entries[0]["directions"], entries[1]["directions"])
        self.assertEqual(chr(65 + again["assigned"]), entries[0]["assigned"])

    def test_a_failed_deal_is_not_logged(self):
        with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
            self.run_cli("--sections", "list,carousel")
        self.assertFalse(self.log.exists())

    def test_no_log_writes_nothing(self):
        with mock.patch.object(dv, "append_log") as append:
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                dv.main(["--no-log"])
        append.assert_not_called()


if __name__ == "__main__":
    unittest.main()
