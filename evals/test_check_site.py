#!/usr/bin/env python3
"""Browser tests for scripts/check_site.py, using a clean and a deliberately broken fixture site, and smaller fixtures for single checks.

The checker is only useful if it separates good from bad, so these tests assert the
exact outcome for every defect planted in evals/fixtures/bad-site and that
evals/fixtures/good-site produces no failure at all.

Requires: pip install playwright && python3 -m playwright install chromium
Without Playwright the module is skipped.
"""
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))  # check_site and check_report ship with the skill
import check_site  # noqa: E402

try:
    from playwright.sync_api import sync_playwright
except ImportError:  # pragma: no cover
    sync_playwright = None

FIXTURES = Path(__file__).resolve().parent / "fixtures"
_results = {}
_pw = _browser = None


def setUpModule():
    global _pw, _browser
    if sync_playwright is None:
        raise unittest.SkipTest("Playwright is not installed")
    _pw = sync_playwright().start()
    _browser = _pw.chromium.launch()
    for name in ("good-site", "bad-site", "overlay-site", "scroll-site", "wordbreak-site", "structure-site"):
        server, base = check_site.serve(FIXTURES / name)
        try:
            with tempfile.TemporaryDirectory() as out:
                _results[name] = check_site.run_checks(f"{base}/index.html", Path(out), _browser)
        finally:
            server.shutdown()
            server.server_close()


def tearDownModule():
    if _browser:
        _browser.close()
    if _pw:
        _pw.stop()


def statuses(name):
    return {c["id"]: c["status"] for c in _results[name]["checks"]}


class GoodSite(unittest.TestCase):
    def test_nothing_fails_and_there_are_no_blockers(self):
        failed = [c for c in _results["good-site"]["checks"] if c["status"] == "fail"]
        self.assertEqual(failed, [], failed)
        self.assertEqual(_results["good-site"]["blockers"], [])

    def test_the_measured_checks_all_pass(self):
        s = statuses("good-site")
        for id_ in ("overflow-320", "overflow-768", "overflow-1440", "word-break-320", "word-break-768",
                    "word-break-1440", "contrast", "focus-visible",
                    "no-js-content", "reduced-motion-animations", "links-valid", "img-alt",
                    "form-labels", "control-names", "page-errors", "console-errors", "structure-neighbours",
                    "structure-sticky"):
            self.assertEqual(s[id_], "pass", f"{id_}: {s[id_]}")

    def test_it_saves_screenshots_at_every_width(self):
        shots = _results["good-site"]["screenshots"]
        for width in check_site.WIDTHS:
            self.assertIn(f"screens/{width}.png", shots)


class BadSite(unittest.TestCase):
    def test_every_planted_failure_is_detected(self):
        s = statuses("bad-site")
        for id_ in ("console-errors", "page-errors", "failed-requests", "lang", "title", "viewport-meta", "h1",
                    "img-alt", "control-names", "form-labels", "contrast", "focus-visible", "links-valid",
                    "overflow-320", "overflow-768", "no-js-content", "reduced-motion-animations"):
            self.assertEqual(s[id_], "fail", f"{id_}: {s[id_]}")

    def test_every_planted_warning_is_detected(self):
        s = statuses("bad-site")
        for id_ in ("heading-order", "main-landmark", "placeholder-links", "tabindex", "image-dimensions",
                    "touch-targets", "reduced-motion-movement", "smooth-scroll-reduced"):
            self.assertEqual(s[id_], "warn", f"{id_}: {s[id_]}")

    def test_the_automatic_blockers_are_reported(self):
        blockers = " ".join(_results["bad-site"]["blockers"])
        for phrase in ("Uncaught JavaScript error", "Sideways scrolling at 320px", "invisible without JavaScript",
                       "No keyboard-visible focus indicator"):
            self.assertIn(phrase, blockers)

    def test_contrast_measurement_matches_known_values(self):
        detail = next(c for c in _results["bad-site"]["checks"] if c["id"] == "contrast")["detail"]
        self.assertIn("2.32:1", detail)  # #aaaaaa on white
        self.assertIn("1.92:1", detail)  # #bbbbbb on white

    def test_overflow_names_the_offending_element(self):
        detail = next(c for c in _results["bad-site"]["checks"] if c["id"] == "overflow-320")["detail"]
        self.assertIn("div.wide", detail)

    def test_broken_links_are_named(self):
        detail = next(c for c in _results["bad-site"]["checks"] if c["id"] == "links-valid")["detail"]
        self.assertIn("#nowhere", detail)
        self.assertIn("/does-not-exist.html", detail)


class StructureSite(unittest.TestCase):
    """Two neighbouring lists of short rows and two sticky splits, and no other defect."""

    def _check(self, id_):
        return next(c for c in _results["structure-site"]["checks"] if c["id"] == id_)

    def test_only_the_structure_rules_are_reported(self):
        flagged = sorted(c["id"] for c in _results["structure-site"]["checks"] if c["status"] != "pass")
        self.assertEqual(flagged, ["structure-neighbours", "structure-sticky"])

    def test_the_measured_sequence_is_recorded(self):
        self.assertEqual(_results["structure-site"]["metrics"]["sections"],
                         ["hero:statement", "section:split-sticky", "section:index", "section:index", "section:grid3",
                          "section:split-sticky"])

    def test_the_neighbours_are_named_by_their_headings(self):
        self.assertIn('3 ("Opening hours"), 4 ("Price list") are both a list of short rows', self._check("structure-neighbours")["detail"])

    def test_both_sticky_splits_are_named(self):
        detail = self._check("structure-sticky")["detail"]
        self.assertIn('"First sticky split"', detail)
        self.assertIn('"Second sticky split"', detail)


class OverlaySite(unittest.TestCase):
    """Text over a backdrop element or an image must be reported as unmeasurable, not guessed."""

    def _contrast(self):
        return next(c for c in _results["overlay-site"]["checks"] if c["id"] == "contrast")

    def test_light_text_on_a_dark_backdrop_is_not_called_a_failure(self):
        samples = " ".join(f["sample"] for f in self._contrast()["failures"])
        self.assertNotIn("Light text on a dark backdrop", samples)  # would be a false 1.2:1 against assumed white
        self.assertNotIn("White text over an image", samples)

    def test_text_in_an_opaque_card_is_still_measured(self):
        samples = [f["sample"] for f in self._contrast()["failures"]]
        self.assertEqual(len(samples), 1)
        self.assertIn("pale grey text", samples[0])  # the genuinely failing card
        detail = self._contrast()["detail"]
        self.assertIn("1 of 2 measured", detail)  # the dark-on-white card was measured and passed
        self.assertIn("could not be measured", detail)

    def test_nothing_else_about_the_fixture_is_flagged(self):
        s = statuses("overlay-site")
        for id_ in ("overflow-320", "page-errors", "links-valid", "no-js-content"):
            self.assertEqual(s[id_], "pass", id_)


class ScrollSite(unittest.TestCase):
    """Contrast is judged in the state a visitor sees, and pseudo-element fills are not guessed at."""

    def _contrast(self):
        return next(c for c in _results["scroll-site"]["checks"] if c["id"] == "contrast")

    def test_a_scroll_driven_fade_is_not_a_failure(self):
        samples = " ".join(f["sample"] for f in self._contrast()["failures"])
        self.assertNotIn("fades in as it reaches", samples)  # dim only while off screen; settled when read

    def test_a_pseudo_element_button_fill_is_unverified_not_failed(self):
        samples = " ".join(f["sample"] for f in self._contrast()["failures"])
        self.assertNotIn("Start now", samples)  # black on a pink ::before fill, not on the black page
        self.assertIn("could not be measured", self._contrast()["detail"])

    def test_genuinely_low_contrast_text_is_still_reported(self):
        failures = self._contrast()["failures"]
        self.assertEqual(len(failures), 1, failures)
        self.assertIn("pale grey", failures[0]["sample"])
        self.assertAlmostEqual(failures[0]["ratio"], 1.92, places=2)

    def test_only_the_grey_card_fails_among_the_measured_text(self):
        # The heading (light on black), the settled fade, and the grey card are measured; only the card fails.
        detail = self._contrast()["detail"]
        self.assertTrue(detail.startswith("1 of 3 measured"), detail)


class WordBreakSite(unittest.TestCase):
    """Words split mid-word are reported, and wraps a reader expects are not."""

    def _details(self):
        return {w: next(c for c in _results["wordbreak-site"]["checks"] if c["id"] == f"word-break-{w}")
                for w in check_site.WIDTHS}

    def test_the_planted_mid_word_breaks_are_named_at_every_width(self):
        for width, c in self._details().items():
            self.assertEqual(c["status"], "warn", width)
            self.assertEqual(sorted(c["words"]), ["Supercalifragilisticexpialidocious", "hello@hollowoak.example"], width)

    def test_expected_wraps_are_not_reported(self):
        # Hyphens, soft hyphens, hyphens:auto, nowrap, Japanese and Arabic text, and an ordinary sentence.
        for width, c in self._details().items():
            for word in ("state-of-the-art-high-performance-everything", "ordinarily", "internationalization",
                         "averyverylongnowrapword", "تقدم", "これは"):
                self.assertFalse(any(word in w for w in c["words"]), f"{word} flagged at {width}px")

    def test_the_legitimate_cases_really_do_wrap(self):
        # Without this, "not reported" could simply mean the text never broke.
        page = _browser.new_page(viewport={"width": 1440, "height": 900})
        server, base = check_site.serve(FIXTURES / "wordbreak-site")
        try:
            page.goto(f"{base}/index.html")
            lines = page.evaluate("""() => Array.from(document.querySelectorAll('.box p')).map((p) => {
                const r = document.createRange(); r.selectNodeContents(p);
                return [p.textContent.trim().slice(0, 6), new Set(Array.from(r.getClientRects()).map((x) => Math.round(x.top))).size]; })""")
        finally:
            page.close()
            server.shutdown()
            server.server_close()
        wrapped = dict(lines)
        for start in ("state-", "extra­", "an ord", "これは日本語"):
            self.assertGreaterEqual(wrapped[start], 2, f"{start!r} does not wrap, so the test proves nothing: {wrapped}")


if __name__ == "__main__":
    unittest.main()
