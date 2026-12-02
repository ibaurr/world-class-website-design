#!/usr/bin/env python3
"""Tests for evals/convergence.py.

Offline: the colour maths, the metrics, the report, and the manifest handling. Browser (skipped without Playwright):
the fingerprint of small purpose-built sites, one per failure found while building the metric, plus the ground-truth
table for every composition pattern and the two pilot sites.
"""
import contextlib
import io
import json
import shutil
import socket
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))  # check_site and check_report ship with the skill
import convergence as cv  # noqa: E402

try:
    from playwright.sync_api import sync_playwright
except ImportError:  # pragma: no cover
    sync_playwright = None

ROOT = Path(__file__).resolve().parents[1]
POPULAR = cv.load_popular()


def popular(**ranks):
    return {"ranks": {k.lower().replace("_", " "): v for k, v in ranks.items()}, "cutoff": 100, "listed": len(ranks)}


def section(**kw):
    base = {"tag": "section", "top": 0, "px": 800, "height": 0.9, "cols": 1, "repeat": 0, "perRow": 0, "rowPx": 0, "stickySide": False,
            "band": False, "maxFont": 18, "chars": 600, "vw": 1440, "vh": 900, "hasH1": False}
    return base | kw


def fp(display="Alpha", text="Beta", hue=190.0, mode="light", sequence=("hero:stack", "section:grid3", "footer:stack"), band=None,
       display_tier="other", text_tier="other"):
    return {"title": "t", "viewport": [1440, 900], "display": display, "display_tier": display_tier, "text": text, "text_tier": text_tier,
            "families": [], "ground": {"hex": "#ffffff", "mode": mode, "lightness": 1, "chroma": 0, "hue": 0},
            "accent": None if hue is None else {"hex": "#336699", "hue": hue, "chroma": 0.1, "lightness": 0.5, "default_band": band},
            "sequence": list(sequence), "section_count": len(sequence)}


class ColourMaths(unittest.TestCase):
    def test_white_black_and_a_red(self):
        L, C, _ = cv.srgb_to_oklch(255, 255, 255)
        self.assertAlmostEqual(L, 1.0, places=2)
        self.assertLess(C, 0.01)
        self.assertAlmostEqual(cv.srgb_to_oklch(0, 0, 0)[0], 0.0, places=3)
        L, C, h = cv.srgb_to_oklch(255, 0, 0)
        for got, want in zip((L, C, h), (0.628, 0.258, 29.2)):
            self.assertAlmostEqual(got, want, delta=0.6)

    def test_it_inverts_the_dealers_conversion(self):
        from diverge import to_hex
        for L, C, h in ((0.6, 0.1, 40), (0.5, 0.12, 190), (0.7, 0.15, 300), (0.4, 0.08, 120)):
            hex_, used = to_hex(L, C, h)
            L2, C2, h2 = cv.srgb_to_oklch(*cv.hex_to_rgb(hex_))
            self.assertAlmostEqual(L2, L, delta=0.01)
            self.assertAlmostEqual(C2, used, delta=0.01)
            self.assertAlmostEqual(h2, h, delta=2.0)


class Colours(unittest.TestCase):
    def test_the_ground_is_the_dominant_background(self):
        g = cv.pick_ground("#ffffff", [["#f4efe6", 5_000_000], ["#111111", 800_000], ["#ff4d00", 90_000]])
        self.assertEqual((g["hex"], g["mode"]), ("#f4efe6", "light"))
        g = cv.pick_ground("#ffffff", [["#101214", 3_000_000], ["#ffffff", 200_000]])
        self.assertEqual(g["mode"], "dark")

    def test_the_accent_is_the_most_prominent_saturated_colour_not_the_ground_or_a_neutral(self):
        colors = [["#f4efe6", 5_000_000], ["#111111", 900_000], ["#ff4d00", 60_000], ["#2a7f9e", 20_000]]
        a = cv.pick_accent(colors, "#f4efe6")
        self.assertEqual(a["hex"], "#ff4d00")
        self.assertIn("peach", a["default_band"])

    def test_a_page_with_no_saturated_colour_has_no_accent(self):
        self.assertIsNone(cv.pick_accent([["#ffffff", 5e6], ["#222222", 1e6], ["#999999", 2e5]], "#ffffff"))

    def test_an_accent_outside_the_default_bands_is_not_flagged(self):
        self.assertIsNone(cv.pick_accent([["#ffffff", 5e6], ["#1b7f8c", 1e5]], "#ffffff")["default_band"])

    def test_the_tint_of_a_neutral_ground_is_not_an_accent(self):
        self.assertIsNone(cv.pick_accent([["#f4efe6", 5e6], ["#ede7dc", 2e6]], "#f4efe6"))


class Fonts(unittest.TestCase):
    def test_tiers(self):
        pop = popular(Fraunces=61, Marcellus=150, Inter=4)
        pop["cutoff"] = 100
        self.assertEqual(cv.font_tier("Fraunces", pop), "common")
        self.assertEqual(cv.font_tier("Marcellus", pop), "popular")
        self.assertEqual(cv.font_tier("Gloock", pop), "other")
        self.assertEqual(cv.font_tier("Georgia", pop), "system")
        self.assertEqual(cv.font_tier("system-ui", pop), "system")
        self.assertEqual(cv.font_tier("Iowan Old Style", pop), "system")  # macOS serif; found in the Plan A batch
        self.assertEqual(cv.font_tier(None, pop), "none")

    def test_the_checked_in_list_puts_the_pilot_fonts_in_the_common_tier(self):
        for name in ("Fraunces", "Instrument Sans", "Caveat", "Geist"):
            self.assertEqual(cv.font_tier(name, POPULAR), "common", name)
        self.assertEqual(cv.font_tier("Gloock", POPULAR), "other")


class Structure(unittest.TestCase):
    def test_each_layout_rule(self):
        cases = [
            (section(hasH1=True, cols=2, chars=285, maxFont=120), 0, 5, "hero:split"),
            (section(hasH1=True, cols=1, chars=198, maxFont=90), 0, 5, "hero:statement"),
            (section(stickySide=True, cols=2), 2, 5, "section:split-sticky"),
            (section(repeat=4, perRow=1, rowPx=640, cols=2), 1, 5, "section:rows-split"),
            (section(repeat=4, perRow=1, rowPx=640, cols=1), 1, 5, "section:rows"),
            (section(repeat=3, perRow=1, rowPx=120, cols=3), 1, 5, "section:index"),
            (section(repeat=3, perRow=3, cols=3), 1, 5, "section:grid3"),
            (section(repeat=8, perRow=8, cols=3), 1, 5, "section:grid4"),
            (section(repeat=4, perRow=2, cols=2), 1, 5, "section:grid2"),
            (section(cols=2), 1, 5, "section:split"),
            (section(cols=3), 1, 5, "section:multi"),
            (section(band=True, chars=150), 1, 5, "section:band"),
            (section(maxFont=96, chars=60), 1, 5, "section:statement"),
            (section(), 1, 5, "section:stack"),
            (section(tag="footer", band=True, chars=30), 5, 5, "footer:band"),
            (section(tag="footer", cols=3), 5, 5, "footer:multi"),
        ]
        for s, i, last, expected in cases:
            self.assertEqual(cv.classify_section(s, i, last), expected, s)

    def test_a_sticky_sidebar_outranks_everything_else(self):
        self.assertEqual(cv.classify_section(section(stickySide=True, repeat=3, perRow=1, rowPx=500, cols=2), 1, 4), "section:split-sticky")

    def test_row_height_is_judged_against_the_viewport(self):
        short = section(repeat=3, perRow=1, rowPx=200, vh=900)
        self.assertEqual(cv.classify_section(short, 1, 4), "section:index")
        self.assertEqual(cv.classify_section(section(repeat=3, perRow=1, rowPx=200, vh=500), 1, 4), "section:rows")

    def test_sequence_distance(self):
        a = ["hero:split", "section:grid3", "footer:band"]
        self.assertEqual(cv.sequence_distance(a, a), 0.0)
        self.assertEqual(cv.sequence_distance(a, ["hero:x", "section:y", "footer:z"]), 1.0)
        self.assertAlmostEqual(cv.sequence_distance(a, ["hero:split", "section:rows", "footer:band"]), 1 / 3, places=3)
        self.assertEqual(cv.sequence_distance(a, a[:2]), round(1 / 3, 3))  # one section missing
        self.assertEqual(cv.sequence_distance(["hero:stack"], ["section:stack"]), 0.5)  # same layout, different role
        self.assertEqual(cv.sequence_distance([], []), 0.0)
        self.assertEqual(cv.sequence_distance(a, []), 1.0)

    def test_sequence_distance_is_symmetric(self):
        a, b = ["hero:split", "section:grid3", "section:band"], ["hero:statement", "section:rows", "footer:band", "section:stack"]
        self.assertEqual(cv.sequence_distance(a, b), cv.sequence_distance(b, a))


class Metrics(unittest.TestCase):
    def test_circular_concentration(self):
        self.assertEqual(cv.circular([40, 40, 40]), (40.0, 1.0))
        self.assertLess(cv.circular([0, 180])[1], 0.01)
        mean, r = cv.circular([350, 10])
        self.assertAlmostEqual(mean % 360, 0.0, delta=0.2)
        self.assertGreater(r, 0.98)
        self.assertEqual(cv.circular([]), (None, None))
        self.assertLess(cv.circular([0, 120, 240])[1], 0.01)

    def test_modal(self):
        self.assertEqual(cv.modal(["a", "a", "b"]), ("a", 0.667))
        self.assertEqual(cv.modal([None, None]), (None, 0.0))

    def test_a_cell_of_identical_builds_is_fully_converged(self):
        cell = cv.summarize_cell([fp(display="Fraunces", display_tier="common", hue=40, band="peach")] * 4)
        self.assertEqual((cell["n"], cell["display_distinct"], cell["display_modal_share"]), (4, 1, 1.0))
        self.assertEqual((cell["accent_concentration"], cell["accent_in_default_band_share"]), (1.0, 1.0))
        self.assertEqual((cell["sequence_distance"], cell["common_tier_share"], cell["opening_modal_share"]), (0.0, 1.0, 1.0))
        self.assertFalse(cell["anecdotal"])

    def test_a_cell_of_varied_builds_is_not(self):
        fps = [fp("A", "B", 20, "light", ("hero:split", "section:grid3", "footer:band")),
               fp("C", "D", 140, "dark", ("hero:statement", "section:rows", "section:band")),
               fp("E", "F", 260, "light", ("hero:stack", "section:index", "footer:stack"))]
        cell = cv.summarize_cell(fps)
        self.assertEqual(cell["display_distinct"], 3)
        self.assertLess(cell["display_modal_share"], 0.4)
        self.assertLess(cell["accent_concentration"], 0.2)
        self.assertGreater(cell["sequence_distance"], 0.6)
        self.assertEqual(cell["light_share"], 0.667)

    def test_fewer_than_three_builds_is_anecdotal(self):
        self.assertTrue(cv.summarize_cell([fp(), fp()])["anecdotal"])
        self.assertFalse(cv.summarize_cell([fp(), fp(), fp()])["anecdotal"])

    def test_one_build_has_no_pairwise_numbers(self):
        cell = cv.summarize_cell([fp()])
        self.assertIsNone(cell["sequence_distance"])

    def test_achromatic_builds_are_counted_and_do_not_break_the_hue_maths(self):
        cell = cv.summarize_cell([fp(hue=None), fp(hue=None), fp(hue=40, band="peach")])
        self.assertEqual(cell["achromatic"], 2)
        self.assertEqual(cell["accent_concentration"], 1.0)

    def test_the_most_common_opening_ignores_short_pages(self):
        fps = [fp(sequence=("hero:a", "section:b", "section:c", "footer:d")), fp(sequence=("hero:a", "section:b", "section:c")),
               fp(sequence=("hero:z", "section:b"))]
        opening, share = cv.modal_opening(fps)
        self.assertEqual((opening, share), (["hero:a", "section:b", "section:c"], 1.0))
        self.assertEqual(cv.modal_opening([fp(sequence=("hero:a",))]), (None, None))


class Comparison(unittest.TestCase):
    def test_a_condition_that_matches_the_reference_scores_one_and_one_that_left_it_scores_zero(self):
        base = [fp("Fraunces", "Inter", 40, "light", ("hero:a", "section:b"), band="peach")] * 3
        same = cv.cross_condition(base, [fp("Fraunces", "Inter", 40, "light", ("hero:a", "section:b"), band="peach")] * 3)
        self.assertEqual((same["display_matches_reference"], same["text_matches_reference"], same["ground_matches_reference"]), (1.0, 1.0, 1.0))
        self.assertEqual(same["cross_sequence_distance"], 0.0)
        left = cv.cross_condition(base, [fp("Gloock", "Hanken", 190, "dark", ("hero:z", "section:y"))] * 3)
        self.assertEqual((left["display_matches_reference"], left["text_matches_reference"], left["ground_matches_reference"]), (0.0, 0.0, 0.0))
        self.assertEqual((left["reference_default_band_share"], left["default_band_share"]), (1.0, 0.0))
        self.assertEqual(left["cross_sequence_distance"], 1.0)

    def test_the_same_font_on_different_briefs_is_reported(self):
        by_brief = {"saas": [fp("Fraunces")], "studio": [fp("Fraunces")], "bakery": [fp("Fraunces")], "docs": [fp("Geologica")]}
        r = cv.reuse_across_briefs(by_brief)
        self.assertEqual((r["briefs"], r["distinct_display_fonts"]), (4, 2))
        self.assertEqual(r["most_reused"], [{"family": "Fraunces", "briefs": 3}])
        self.assertEqual(cv.reuse_across_briefs({"a": [fp("X")], "b": [fp("Y")]})["most_reused"], [])

    def test_analyse_builds_every_section_and_skips_a_brief_with_no_baseline(self):
        cells = {("a", "baseline"): [fp()] * 3, ("a", "with-skill"): [fp("Z")] * 3, ("b", "with-skill"): [fp("Q")] * 3}
        r = cv.analyse(cells)
        self.assertIn("a|with-skill", r["compare"])
        self.assertNotIn("b|with-skill", r["compare"])
        self.assertEqual(set(r["pooled"]), {"baseline", "with-skill"})
        self.assertEqual(r["briefs"], ["a", "b"])


class Report(unittest.TestCase):
    def setUp(self):
        self.cells = {("studio", "baseline"): [fp("Fraunces", display_tier="common", hue=40, band="peach")] * 3,
                      ("studio", "with-skill"): [fp("Gloock", hue=190), fp("Syne", hue=300), fp("Unbounded", hue=110, mode="dark")],
                      ("bakery", "baseline"): [fp("Fraunces", display_tier="common", hue=40, band="peach")] * 3,
                      ("bakery", "with-skill"): [fp("Young Serif", hue=150)] * 2}
        self.md = cv.render_report(cv.analyse(self.cells), self.cells)

    def test_every_section_and_the_honest_framing_are_present(self):
        for heading in ("## Within each brief and condition", "## Against the baseline condition", "## The same font on different briefs",
                        "## Each build", "## Limits of this measurement"):
            self.assertIn(heading, self.md)
        self.assertIn("not a quality score", self.md)
        self.assertIn("not a Creativity score", self.md)

    def test_thin_cells_are_marked_anecdotal(self):
        self.assertIn("2 (anecdotal)", self.md)
        self.assertNotIn("3 (anecdotal)", self.md)

    def test_the_headline_numbers_show_up(self):
        self.assertIn("Fraunces on 2 briefs", self.md)  # the baseline reuses one font across both briefs
        self.assertIn("| studio | baseline | 3 | 1 |", self.md)
        self.assertIn("100%", self.md)

    def test_every_build_is_listed_with_its_sequence(self):
        builds = self.md.split("## Each build")[1].split("## Limits")[0]
        rows = [line for line in builds.splitlines() if line.startswith(("| studio", "| bakery"))]
        self.assertEqual(len(rows), 11)  # 3 + 3 + 3 + 2 builds, one row each
        self.assertTrue(all("hero:stack > section:grid3 > footer:stack" in r for r in rows))

    def test_a_single_cell_report_does_not_break(self):
        one = {("a", "baseline"): [fp()]}
        md = cv.render_report(cv.analyse(one), one)
        self.assertIn("1 (anecdotal)", md)
        self.assertNotIn("## Against", md)


class ManifestAndCli(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        for name in ("a", "b"):
            (self.root / name).mkdir()
            (self.root / name / "index.html").write_text("<p>x</p>", encoding="utf-8")

    def tearDown(self):
        self._tmp.cleanup()

    def write(self, data):
        p = self.root / "m.json"
        p.write_text(json.dumps(data), encoding="utf-8")
        return p

    def test_a_valid_manifest_loads_and_resolves_paths(self):
        runs = cv.load_manifest(self.write({"runs": [{"brief": "x", "condition": "baseline", "run": 1, "site": "a"},
                                                      {"brief": "x", "condition": "with-skill", "run": 1, "site": "b"}]}))
        self.assertEqual([r["condition"] for r in runs], ["baseline", "with-skill"])
        self.assertTrue(runs[0]["site"].is_absolute())

    def test_the_blind_copy_manifest_layout_also_works(self):
        runs = cv.load_manifest(self.write({"brief": "evals/briefs/studio-portfolio.md",
                                            "runs": [{"condition": "baseline", "run": 1, "site": "a", "check": "ignored"}]}))
        self.assertEqual(runs[0]["brief"], "studio-portfolio")

    def test_bad_manifests_are_refused_with_a_reason(self):
        good = {"brief": "x", "condition": "c", "run": 1, "site": "a"}
        for label, data in {"no runs": {"runs": []}, "missing condition": {"runs": [{**good, "condition": ""}]},
                            "no brief": {"runs": [{k: v for k, v in good.items() if k != "brief"}]},
                            "duplicate": {"runs": [good, good]}, "no site": {"runs": [{**good, "site": "nowhere"}]}}.items():
            with self.assertRaises(cv.ManifestError, msg=label):
                cv.load_manifest(self.write(data))

    def test_the_report_can_be_rebuilt_from_saved_fingerprints_without_a_browser(self):
        raw = {"title": "t", "viewport": [1440, 900], "docHeight": 2000, "display": "Fraunces", "displaySize": 90, "text": "Inter",
               "families": [["Inter", 900]], "colors": [["#f4efe6", 3e6], ["#c2410c", 4e4]], "canvas": "#f4efe6",
               "sections": [section(hasH1=True, cols=2, maxFont=90), section(repeat=3, perRow=3, cols=3), section(tag="footer", chars=20)]}
        fdir = self.root / "fps"
        fdir.mkdir()
        for cond in ("baseline", "with-skill"):
            for run in (1, 2, 3):
                (fdir / f"x__{cond}-{run}.json").write_text(json.dumps({"brief": "x", "condition": cond, "run": run, "raw": raw}), encoding="utf-8")
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = cv.main(["--from-fingerprints", str(fdir), "--out", str(self.root / "out")])
        self.assertEqual(code, 0)
        self.assertIn("Fraunces", out.getvalue())
        self.assertTrue((self.root / "out" / "convergence.md").is_file())
        data = json.loads((self.root / "out" / "convergence.json").read_text(encoding="utf-8"))
        self.assertEqual(data["cells"]["x|baseline"]["n"], 3)
        self.assertIsNotNone(data["cells"]["x|baseline"]["accent_mean_hue"])

    def test_the_cli_needs_input(self):
        with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
            cv.main(["--out", str(self.root / "o")])
        with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
            cv.main(["--from-fingerprints", str(self.root / "nothing"), "--out", str(self.root / "o")])


# --------------------------------------------------------------------------
# Browser tests.
# --------------------------------------------------------------------------
HEAD = ('<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">'
        '<title>t</title><style>%s</style></head><body>%s</body></html>')
SITES = {
    "cards": HEAD % (
        "body{margin:0;background:#111;color:#eee;font:16px/1.5 Arial,sans-serif}.hero{padding:120px 40px;min-height:600px}"
        "h1{font:700 96px/1 Georgia,serif;margin:0}.btn{display:inline-block;padding:12px 24px;background:#e8590c;color:#111;margin-top:24px}"
        ".cards{display:grid;grid-template-columns:repeat(3,1fr);gap:24px;padding:60px 40px}.card{background:#1d1d1d;padding:24px;min-height:220px}"
        ".card h3{margin:0 0 8px}footer{padding:24px 40px;background:#181818}",
        '<main><section class="hero"><h1>Make something</h1><a class="btn" href="#">Start</a></section>'
        '<section class="cards">' + "".join(f'<article class="card"><h3>Card {i}</h3><p>Words about one thing here.</p></article>' for i in range(3)) +
        '</section></main><footer>Fine print</footer>'),
    "reveal": HEAD % (
        "body{margin:0;font:16px/1.5 Arial,sans-serif;background:#fff;color:#222}.row{display:grid;grid-template-columns:1fr 1fr;gap:40px;padding:60px 40px;"
        "min-height:380px;opacity:0;transition:opacity .2s}.row.in{opacity:1}.mono{font-family:'Courier New',monospace}",
        '<main><section><h1 style="margin:0;padding:40px;font:700 60px Georgia,serif">Work</h1>' + "".join(
            f'<article class="row"><svg width="500" height="300" viewBox="0 0 500 300"><rect width="500" height="300" fill="#ccc"/></svg>'
            f'<div><h3>Project {i}</h3><p class="mono">{"Monospaced words that only appear once the row is revealed. " * 6}</p></div></article>' for i in range(4)) +
        '</section></main><script>document.querySelectorAll(".row").forEach(r=>{const io=new IntersectionObserver(es=>es.forEach(e=>{'
        'if(e.isIntersecting)r.classList.add("in")}),{threshold:.2});io.observe(r)});</script>'),
    "splittext": HEAD % (
        "body{margin:0;font:16px/1.4 Arial,sans-serif;background:#f4efe6;color:#111}.hero{position:relative;min-height:880px;display:grid;place-items:center}"
        ".hero h1{margin:0;font:400 110px/1 Georgia,serif}.w{display:inline-block}.corner{position:absolute;bottom:24px;font-size:13px;max-width:240px;margin:0}"
        ".l{left:24px}.r{right:24px}",
        '<main><section class="hero"><h1>' + " ".join(f'<span class="w">{w}</span>' for w in "We make quiet things that are hard".split()) +
        '</h1><p class="corner l">A short line about who we are, in the corner.</p><a class="corner r" href="#">Selected work</a></section></main>'),
    "decoration": HEAD % (
        "body{margin:0;font:16px/1.5 Arial,sans-serif;background:#fff;color:#222}.list{margin:0;padding:40px;list-style:none}"
        ".list li{display:flex;flex-direction:column;gap:6px;padding:20px 0;min-height:130px;border-top:1px solid #ccc}"
        ".art{display:flex;flex-wrap:wrap;gap:8px;padding:0 40px}.dot{width:120px;height:120px;background:#eee}",
        '<main><section><h2 style="margin:0;padding:40px;font:400 40px Georgia,serif">Things</h2><ul class="list">'
        + "".join(f"<li><strong>Row {i}</strong><span>One plain line about it, set as an index row.</span></li>" for i in range(4)) + '</ul>'
        '<div class="art">' + "".join('<div class="dot"><span></span><span></span></div>' for _ in range(12)) + '</div></section></main>'),
    "stickybar": HEAD % (
        "body{margin:0;font:16px/1.5 Arial,sans-serif;background:#fff;color:#222}.bar{position:sticky;top:0;background:#eee;padding:12px 40px}"
        "section{min-height:1200px}section h1{margin:0;padding:40px;font:700 50px Georgia,serif}section p{padding:0 40px;max-width:600px}",
        '<main><section><div class="bar">A full-width bar that sticks</div><h1>Heading</h1>' + "<p>A paragraph of ordinary reading text.</p>" * 6 + '</section></main>'),
    "hiddenparent": HEAD % (
        "body{margin:0;font:16px/1.5 Arial,sans-serif;background:#fff;color:#222}h1{margin:0;padding:40px;font:700 60px Georgia,serif}",
        '<main><section><h1>Visible</h1><p style="padding:0 40px">Plain visible text in Arial, enough of it to be the body font.</p>'
        '<div style="opacity:0"><p style="padding:0 40px;font-family:Courier New,monospace">' + "Hidden text that no visitor can see. " * 30 + '</p></div></section></main>'),
    "mono": HEAD % (
        "body{margin:0;background:#fff;color:#222;font:16px/1.5 Arial,sans-serif}h1{margin:0;padding:80px 40px;font:700 80px Arial,sans-serif;color:#000}"
        "p{padding:0 40px;color:#555}",
        '<main><section><h1>Plain</h1><p>No colour anywhere on this page, only greys.</p></section></main>'),
}
PATTERN_TOKENS_1440 = {  # what the classifier says about each composition skeleton, read against the rendered skeleton
    "type-hero": "hero:statement", "split-hero": "hero:split", "index-hero": "hero:index", "statement-hero": "hero:statement",
    "stage-hero": "hero:stack", "index-list": "section:index", "split-sticky": "section:split-sticky", "offset-gallery": "section:grid2",
    "ruled-columns": "section:grid3", "big-numbers": "section:grid3", "timeline-rail": "section:index", "marginalia": "section:split",
    "band": "section:band", "two-voice": "section:split", "sentence-form": "section:stack", "ruled-form": "section:index",
    "pull-statement": "section:stack", "quiet-footer": "footer:multi", "specimen-grid": "section:grid4", "finale-footer": "footer:statement",
    "long-read": "section:stack", "spec-table": "section:index", "disclosure-list": "section:index",
}
# Patterns the classifier cannot tell apart, because they have the same geometry. Writing the groups down keeps the
# metric honest about how much structural difference it can see.
INDISTINGUISHABLE = [{"type-hero", "statement-hero"}, {"index-list", "timeline-rail", "ruled-form", "spec-table", "disclosure-list"},
                     {"ruled-columns", "big-numbers"},
                     {"marginalia", "two-voice"}, {"sentence-form", "pull-statement", "long-read"}]


def google_fonts_reachable() -> bool:
    try:
        socket.create_connection(("fonts.googleapis.com", 443), timeout=3).close()
        return True
    except OSError:
        return False


@unittest.skipIf(sync_playwright is None, "Playwright is not installed")
class BrowserFingerprints(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from check_site import scroll_through, serve
        cls._tmp = tempfile.TemporaryDirectory()
        root = Path(cls._tmp.name)
        cls.fps = {}
        with sync_playwright() as pw:
            browser = pw.chromium.launch()
            for name, html in SITES.items():
                d = root / name
                d.mkdir()
                (d / "index.html").write_text(html, encoding="utf-8")
                server, base = serve(d)
                try:
                    page = browser.new_page(viewport={"width": 1440, "height": 900})
                    page.goto(f"{base}/index.html")
                    page.wait_for_timeout(300)
                    scroll_through(page)
                    cls.fps[name] = cv.fingerprint(cv.read_page(page), POPULAR)
                    page.close()
                finally:
                    server.shutdown()
                    server.server_close()
            browser.close()

    @classmethod
    def tearDownClass(cls):
        cls._tmp.cleanup()

    def test_type_colour_and_structure_of_a_simple_site(self):
        f = self.fps["cards"]
        self.assertEqual((f["display"], f["text"]), ("Georgia", "Arial"))
        self.assertEqual((f["display_tier"], f["text_tier"]), ("system", "system"))
        self.assertEqual(f["ground"]["mode"], "dark")
        expected_hue = cv.srgb_to_oklch(0xe8, 0x59, 0x0c)[2]
        self.assertAlmostEqual(f["accent"]["hue"], expected_hue, delta=2.0)
        self.assertIn("peach", f["accent"]["default_band"])
        self.assertEqual(f["sequence"], ["hero:statement", "section:grid3", "footer:stack"])

    def test_content_that_reveals_on_scroll_is_counted(self):
        # The monospaced paragraphs are at opacity 0 until their row scrolls into view. Without the scroll-through they
        # are invisible to the measurement and the family would be missing.
        families = dict(self.fps["reveal"]["families"])
        self.assertIn("Courier New", families)
        self.assertGreater(families["Courier New"], 1000)

    def test_alternating_rows_are_recognised(self):
        self.assertEqual(self.fps["reveal"]["sequence"], ["hero:rows-split"])  # a lone first section with an h1 is read as the hero

    def test_split_text_words_and_corner_labels_do_not_make_a_split_or_a_grid(self):
        self.assertEqual(self.fps["splittext"]["sequence"], ["hero:statement"])

    def test_a_decorative_repeat_does_not_beat_the_real_rows(self):
        # Twelve decorative squares outnumber the four index rows, but the rows cover far more of the section.
        self.assertEqual(self.fps["decoration"]["sequence"], ["section:index"])

    def test_a_full_width_sticky_bar_is_not_a_sticky_sidebar(self):
        self.assertNotIn("section:split-sticky", self.fps["stickybar"]["sequence"])
        self.assertNotIn("hero:split-sticky", self.fps["stickybar"]["sequence"])

    def test_text_inside_an_invisible_parent_is_not_counted(self):
        # Computed opacity does not inherit, so this needs the product up the tree. A visitor cannot see this text.
        families = dict(self.fps["hiddenparent"]["families"])
        self.assertNotIn("Courier New", families)
        self.assertEqual(self.fps["hiddenparent"]["text"], "Arial")

    def test_a_page_with_only_greys_has_no_accent(self):
        self.assertIsNone(self.fps["mono"]["accent"])
        self.assertEqual(self.fps["mono"]["ground"]["mode"], "light")


@unittest.skipIf(sync_playwright is None, "Playwright is not installed")
class EndToEnd(unittest.TestCase):
    """The real driver, from a manifest to the report, on two small sites."""

    def test_the_cli_measures_sites_scrolls_first_and_writes_everything(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            runs = []
            for name, cond in (("cards", "baseline"), ("reveal", "with-skill")):
                (root / name).mkdir()
                (root / name / "index.html").write_text(SITES[name], encoding="utf-8")
                runs.append({"brief": "demo", "condition": cond, "run": 1, "site": name})
            manifest = root / "m.json"
            manifest.write_text(json.dumps({"runs": runs}), encoding="utf-8")
            with contextlib.redirect_stdout(io.StringIO()) as out:
                self.assertEqual(cv.main([str(manifest), "--out", str(root / "out")]), 0)
            self.assertIn("# Convergence report", out.getvalue())
            for part in ("convergence.md", "convergence.json", "fingerprints/demo__baseline-1.json",
                         "fingerprints/demo__with-skill-1.json", "screens/demo__baseline-1.png", "screens/demo__with-skill-1.png"):
                self.assertTrue((root / "out" / part).is_file(), part)
            self.assertGreater((root / "out" / "screens" / "demo__baseline-1.png").stat().st_size, 5000)
            saved = json.loads((root / "out" / "fingerprints" / "demo__with-skill-1.json").read_text(encoding="utf-8"))
            families = dict(saved["raw"]["families"])
            # The first row is already on screen, so the family alone proves nothing. Only scrolling reveals the other three
            # rows, and with them most of the text.
            self.assertGreater(families.get("Courier New", 0), 1000, "the driver must scroll first, or content that reveals on scroll is missing")
            self.assertEqual(saved["fingerprint"]["sequence"], ["hero:rows-split"])
            # ...and the saved measurements rebuild the same report without a browser.
            with contextlib.redirect_stdout(io.StringIO()):
                cv.main(["--from-fingerprints", str(root / "out" / "fingerprints"), "--out", str(root / "again")])
            self.assertEqual((root / "out" / "convergence.md").read_text(encoding="utf-8"),
                             (root / "again" / "convergence.md").read_text(encoding="utf-8"))

    def test_no_screenshots_flag_skips_them(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "a").mkdir()
            (root / "a" / "index.html").write_text(SITES["mono"], encoding="utf-8")
            manifest = root / "m.json"
            manifest.write_text(json.dumps({"runs": [{"brief": "d", "condition": "baseline", "run": 1, "site": "a"}]}), encoding="utf-8")
            with contextlib.redirect_stdout(io.StringIO()):
                cv.main([str(manifest), "--out", str(root / "out"), "--no-screenshots"])
            self.assertFalse((root / "out" / "screens").exists())


@unittest.skipIf(sync_playwright is None, "Playwright is not installed")
class CompositionGroundTruth(unittest.TestCase):
    """Every composition skeleton, rendered alone, against the token the classifier should give it at desktop width."""

    @classmethod
    def setUpClass(cls):
        sys.path.insert(0, str(ROOT / "scripts"))
        import test_composition as tc
        cls.patterns = tc.PATTERNS
        cls.page_for = tc.SkeletonsRender.page_for
        cls.tokens_css = tc.TOKENS.read_text(encoding="utf-8")
        cls.found = {}
        with sync_playwright() as pw:
            browser = pw.chromium.launch()
            holder = type("H", (), {"tokens": cls.tokens_css})()
            for pid, pattern in cls.patterns.items():
                page = browser.new_page(viewport={"width": 1440, "height": 900})
                page.set_content(cls.page_for(holder, pattern))
                page.wait_for_timeout(60)
                cls.found[pid] = cv.fingerprint(cv.read_page(page), POPULAR)["sequence"]
                page.close()
            browser.close()

    def test_every_pattern_gets_its_expected_token(self):
        self.assertEqual(set(self.found), set(PATTERN_TOKENS_1440))
        for pid, expected in PATTERN_TOKENS_1440.items():
            self.assertEqual(self.found[pid][-1:], [expected], f"{pid}: {self.found[pid]}")

    def test_the_documented_collapses_are_the_only_ones(self):
        by_token = {}
        for pid, seq in self.found.items():
            by_token.setdefault(seq[-1], set()).add(pid)
        groups = [g for g in by_token.values() if len(g) > 1]
        # stage-hero and the form, which land beside other patterns only through shared generic tokens, are listed as groups too
        documented = INDISTINGUISHABLE + [{"stage-hero"}]
        for g in groups:
            self.assertTrue(any(g <= d for d in documented) or len(g) == 1, f"undocumented collapse: {g}")
        self.assertGreaterEqual(len(by_token), 11, "the classifier should tell apart at least eleven kinds of section")


@unittest.skipIf(sync_playwright is None, "Playwright is not installed")
class PilotSites(unittest.TestCase):
    """The two sites the pilot built, whose tokens were checked against annotated full-page screenshots."""

    @classmethod
    def setUpClass(cls):
        if not google_fonts_reachable():
            raise unittest.SkipTest("the pilot sites load Google Fonts and the network is not reachable")
        from check_site import scroll_through, serve
        cls.fps = {}
        with sync_playwright() as pw:
            browser = pw.chromium.launch()
            for name in ("baseline-1", "with-skill-1"):
                server, base = serve(ROOT / "evals" / "pilots" / "studio-portfolio" / "sites" / name)
                try:
                    page = browser.new_page(viewport={"width": 1440, "height": 900})
                    page.goto(f"{base}/index.html", wait_until="load")
                    try:
                        page.wait_for_load_state("networkidle", timeout=8000)
                    except Exception:
                        pass
                    page.wait_for_timeout(1500)
                    scroll_through(page)
                    cls.fps[name] = cv.fingerprint(cv.read_page(page), POPULAR)
                    page.close()
                finally:
                    server.shutdown()
                    server.server_close()
            browser.close()

    def test_the_known_convergence_is_detected(self):
        a, b = self.fps["baseline-1"], self.fps["with-skill-1"]
        self.assertEqual((a["display"], a["text"]), ("Fraunces", "Instrument Sans"))
        self.assertEqual((b["display"], b["text"]), ("Fraunces", "Instrument Sans"))
        self.assertEqual((a["display_tier"], b["display_tier"]), ("common", "common"))
        self.assertTrue(a["accent"]["default_band"] and b["accent"]["default_band"])
        self.assertLess(abs(a["accent"]["hue"] - b["accent"]["hue"]), 5)
        self.assertEqual((a["ground"]["mode"], b["ground"]["mode"]), ("light", "light"))
        cross = cv.cross_condition([a], [b])
        self.assertEqual((cross["display_matches_reference"], cross["text_matches_reference"]), (1.0, 1.0))

    def test_the_page_structures_match_what_the_screenshots_show(self):
        self.assertEqual(self.fps["baseline-1"]["sequence"],
                         ["hero:split", "section:rows-split", "section:grid3", "section:split", "section:band", "footer:band"])
        self.assertEqual(self.fps["with-skill-1"]["sequence"],
                         ["hero:statement", "section:rows-split", "section:index", "section:band", "footer:band"])

    def test_both_built_the_work_section_as_alternating_image_and_text_rows(self):
        self.assertEqual(self.fps["baseline-1"]["sequence"][1], self.fps["with-skill-1"]["sequence"][1])
        self.assertEqual(self.fps["baseline-1"]["sequence"][1], "section:rows-split")


if __name__ == "__main__":
    unittest.main()
