#!/usr/bin/env python3
"""Tests for references/templates: tokens.css, the brief template, and the final-report template.

The offline tests need only the standard library. The browser tests load tokens.css in
Chromium and check what it computes; they are skipped when Playwright is not installed.
"""
from __future__ import annotations

import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_report  # noqa: E402

try:
    from playwright.sync_api import sync_playwright
except ImportError:  # pragma: no cover
    sync_playwright = None

TEMPLATES = ROOT / "references" / "templates"
TOKENS = (TEMPLATES / "tokens.css").read_text(encoding="utf-8")
DEMOS = ROOT / "references" / "recipes" / "demos"


def luminance(hex_colour: str) -> float:
    h = hex_colour.lstrip("#")
    channels = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    lin = [c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4 for c in channels]
    return 0.2126 * lin[0] + 0.7152 * lin[1] + 0.0722 * lin[2]


def contrast(a: str, b: str) -> float:
    la, lb = luminance(a), luminance(b)
    return (max(la, lb) + 0.05) / (min(la, lb) + 0.05)


def role_values(role: str) -> list[str]:
    """Every value assigned to --color-<role>, in file order: light, dark (media), dark (explicit)."""
    return re.findall(rf"--color-{role}:\s*(#[0-9a-fA-F]{{6}})", TOKENS)


def palette(index: int) -> dict[str, str]:
    return {r: role_values(r)[index] for r in
            ("bg", "surface", "ink", "ink-muted", "line-strong", "accent", "on-accent")}


class TokenContract(unittest.TestCase):
    def test_every_motion_token_the_recipes_use_is_defined(self):
        used = set()
        for demo in DEMOS.glob("*.html"):
            used |= set(re.findall(r"var\((--(?:ease|dur|stagger)[\w-]*)", demo.read_text(encoding="utf-8")))
        defined = set(re.findall(r"^\s*(--[\w-]+)\s*:", TOKENS, re.M))
        self.assertTrue(used, "no motion tokens found in the demos; the test is not looking at anything")
        self.assertEqual(sorted(used - defined), [], "recipes read tokens that tokens.css does not define")

    def test_the_two_dark_blocks_agree(self):
        for role in ("bg", "surface", "ink", "ink-muted", "line", "line-strong", "accent", "on-accent"):
            values = role_values(role)
            self.assertEqual(len(values), 3, f"--color-{role} should appear in light, dark media, and dark explicit")
            self.assertEqual(values[1], values[2], f"--color-{role}: the two dark blocks differ")

    def test_palette_meets_wcag_contrast_in_both_modes(self):
        for mode, index in (("light", 0), ("dark", 1)):
            c = palette(index)
            checks = [
                ("ink on bg", c["ink"], c["bg"], 4.5), ("ink on surface", c["ink"], c["surface"], 4.5),
                ("muted on bg", c["ink-muted"], c["bg"], 4.5), ("muted on surface", c["ink-muted"], c["surface"], 4.5),
                ("accent on bg", c["accent"], c["bg"], 4.5), ("accent on surface", c["accent"], c["surface"], 4.5),
                ("on-accent on accent", c["on-accent"], c["accent"], 4.5),
                ("line-strong on bg", c["line-strong"], c["bg"], 3.0), ("line-strong on surface", c["line-strong"], c["surface"], 3.0),
            ]
            for label, fg, bg, need in checks:
                self.assertGreaterEqual(contrast(fg, bg), need, f"{mode}: {label} is {contrast(fg, bg):.2f}:1, needs {need}")

    def test_reduced_motion_zeroes_every_duration_and_the_stagger(self):
        block = re.search(r"@media \(prefers-reduced-motion: reduce\) \{(.*?)\n\}", TOKENS, re.S).group(1)
        durations = set(re.findall(r"^\s*(--dur-[\w-]+)\s*:", TOKENS.split("@media")[0], re.M))
        self.assertTrue(durations)
        for name in durations | {"--stagger"}:
            self.assertRegex(block, rf"{re.escape(name)}:\s*0(\.0+1ms|ms)", f"{name} is not neutralised")


class TemplateDocs(unittest.TestCase):
    def test_the_final_report_template_satisfies_the_report_contract(self):
        text = (TEMPLATES / "final-report.md").read_text(encoding="utf-8")
        failed = [r for r in check_report.check_report(text) if r["status"] == "fail"]
        self.assertEqual(failed, [], failed)

    def test_the_brief_template_has_every_required_line(self):
        text = (TEMPLATES / "brief.md").read_text(encoding="utf-8").casefold()
        for phrase in ("ambition level", "big idea", "signature moment", "motion system", "ease-out", "typography",
                       "color", "reduced-motion", "not provided"):
            self.assertIn(phrase, text)


@unittest.skipIf(sync_playwright is None, "Playwright is not installed")
class TokensInBrowser(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pw = sync_playwright().start()
        cls.browser = cls.pw.chromium.launch()

    @classmethod
    def tearDownClass(cls):
        cls.browser.close()
        cls.pw.stop()

    def page(self, width=1440, scheme="light", reduced=False, html_attrs=""):
        ctx = self.browser.new_context(viewport={"width": width, "height": 900}, color_scheme=scheme,
                                       reduced_motion="reduce" if reduced else "no-preference")
        self.addCleanup(ctx.close)
        page = ctx.new_page()
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.set_content(f"<!doctype html><html {html_attrs}><head><style>{TOKENS}</style></head><body>"
                         + "".join(f'<p id="s{n}" style="font-size:var(--step-{n}); margin:0">x</p>'
                                   for n in ("-1", "0", "1", "2", "3", "4", "5", "display"))
                         + "</body></html>")
        self.addCleanup(lambda: self.assertEqual(errors, []))
        return page

    def var(self, page, name):
        return page.evaluate(f"getComputedStyle(document.documentElement).getPropertyValue('{name}').trim()")

    def sizes(self, page):
        names = ["-1", "0", "1", "2", "3", "4", "5", "display"]
        return [page.evaluate(f"parseFloat(getComputedStyle(document.getElementById('s{n}')).fontSize)") for n in names]

    def test_type_steps_grow_and_stay_within_their_bounds(self):
        small, large = self.sizes(self.page(width=320)), self.sizes(self.page(width=1440))
        self.assertEqual(small, sorted(small))
        self.assertEqual(large, sorted(large))
        self.assertAlmostEqual(small[0], 12.8, delta=0.3)   # --step--1 floor, 0.8rem
        self.assertAlmostEqual(small[1], 16.0, delta=0.3)   # body text never below 16px
        self.assertAlmostEqual(large[6], 96.0, delta=0.5)   # --step-5 cap, 6rem
        self.assertAlmostEqual(large[7], 144.0, delta=0.5)  # --step-display cap, 9rem
        for lo, hi in zip(small, large):
            self.assertLessEqual(lo, hi + 0.01)

    def test_a_mid_width_lands_between_the_floor_and_the_cap(self):
        mid, small, large = (self.sizes(self.page(width=w)) for w in (768, 320, 1440))
        for m, lo, hi in zip(mid, small, large):
            self.assertGreaterEqual(m, lo - 0.01)
            self.assertLessEqual(m, hi + 0.01)

    def test_colour_roles_follow_the_system_scheme_and_an_explicit_choice(self):
        self.assertEqual(self.var(self.page(scheme="light"), "--color-bg"), "#f6f3ee")
        self.assertEqual(self.var(self.page(scheme="dark"), "--color-bg"), "#12110f")
        self.assertEqual(self.var(self.page(scheme="dark", html_attrs='data-theme="light"'), "--color-bg"), "#f6f3ee")
        self.assertEqual(self.var(self.page(scheme="light", html_attrs='data-theme="dark"'), "--color-bg"), "#12110f")

    def test_reduced_motion_makes_every_tokenised_duration_effectively_instant(self):
        on, off = self.page(reduced=False), self.page(reduced=True)
        self.assertEqual(self.var(on, "--dur-reveal"), "0.9s")
        self.assertEqual(self.var(on, "--stagger"), "60ms")
        for name in ("--dur-micro", "--dur-ui", "--dur-settle", "--dur-reveal", "--dur-scene"):
            self.assertEqual(self.var(off, name), "0.01ms", name)
        self.assertEqual(self.var(off, "--stagger"), "0ms")

    def test_the_base_rules_apply_the_tokens(self):
        page = self.page(scheme="light")
        self.assertEqual(page.evaluate("getComputedStyle(document.body).backgroundColor"), "rgb(246, 243, 238)")
        self.assertEqual(page.evaluate("getComputedStyle(document.body).color"), "rgb(21, 19, 15)")


if __name__ == "__main__":
    unittest.main()
