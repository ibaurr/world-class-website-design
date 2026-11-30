#!/usr/bin/env python3
"""Tests for references/composition.md and scripts/data/composition-patterns.json.

Offline: every pattern has the same parts, and the markdown and the JSON agree on which patterns exist.
Browser (skipped without Playwright): each skeleton, rendered with the real design tokens, has no sideways
overflow and throws no errors at 320, 768, and 1440 px.
"""
import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DOC = ROOT / "references" / "composition.md"
DATA = ROOT / "scripts" / "data" / "composition-patterns.json"
TOKENS = ROOT / "references" / "templates" / "tokens.css"
REQUIRED_LABELS = ("**Use when:**", "**Avoid when:**", "**Mobile:**", "**Accessibility:**")
HEADING = re.compile(r"^### (.+?) \(`([a-z-]+)`\)\s*$", re.M)

try:
    from playwright.sync_api import sync_playwright
except ImportError:  # pragma: no cover
    sync_playwright = None


def parse_patterns(text: str) -> dict:
    """Map pattern id to {'name', 'body', 'html', 'css'} from the markdown."""
    found = {}
    matches = list(HEADING.finditer(text))
    for i, m in enumerate(matches):
        end = matches[i + 1].start() if i + 1 < len(matches) else len(text)
        body = text[m.end():end]
        # Stop at the next level-2 heading so the closing section is not read as part of the last pattern.
        body = re.split(r"^## ", body, maxsplit=1, flags=re.M)[0]
        html = re.findall(r"```html\n(.*?)```", body, re.S)
        css = re.findall(r"```css\n(.*?)```", body, re.S)
        found[m.group(2)] = {"name": m.group(1), "body": body, "html": html, "css": css}
    return found


def github_anchor(heading: str) -> str:
    """GitHub's anchor for a heading: lower-case, punctuation dropped, spaces to hyphens."""
    return re.sub(r"[^a-z0-9 -]", "", heading.lower()).replace(" ", "-")


DOC_TEXT = DOC.read_text(encoding="utf-8")
PATTERNS = parse_patterns(DOC_TEXT)
DATA_JSON = json.loads(DATA.read_text(encoding="utf-8"))


class DocumentStructure(unittest.TestCase):
    def test_every_pattern_has_the_same_parts(self):
        for pid, p in PATTERNS.items():
            for label in REQUIRED_LABELS:
                self.assertIn(label, p["body"], f"{pid} is missing {label}")
            self.assertEqual(len(p["html"]), 1, f"{pid} needs exactly one html block")
            self.assertEqual(len(p["css"]), 1, f"{pid} needs exactly one css block")

    def test_each_snippet_is_copy_ready_on_its_own(self):
        # A snippet may not lean on a rule that only another snippet defines. Found by looking at the render:
        # a "visually hidden" label showed on the page because its rule lived in a different pattern's CSS.
        for pid, p in PATTERNS.items():
            used = set(re.findall(r'class="([^"]+)"', p["html"][0]))
            classes = {c for group in used for c in group.split()}
            if "visually-hidden" in classes:
                self.assertIn(".visually-hidden", p["css"][0], f"{pid} uses .visually-hidden without defining it")

    def test_links_are_styled_not_left_as_browser_blue(self):
        for pid, p in PATTERNS.items():
            if re.search(r"<a\b", p["html"][0]) and "color" not in p["css"][0]:
                self.fail(f"{pid} has links but its CSS sets no color at all")

    def test_markdown_and_data_list_the_same_patterns(self):
        self.assertEqual(sorted(PATTERNS), sorted(p["id"] for p in DATA_JSON["patterns"]))

    def test_names_match(self):
        for entry in DATA_JSON["patterns"]:
            self.assertEqual(PATTERNS[entry["id"]]["name"], entry["name"], entry["id"])

    def test_data_uses_only_the_declared_vocabulary(self):
        kinds, needs = set(DATA_JSON["content_kinds"]), set(DATA_JSON["needs_vocabulary"])
        for p in DATA_JSON["patterns"]:
            self.assertIn(p["kind"], ("hero", "section"), p["id"])
            self.assertLessEqual(set(p["suits"]), kinds, p["id"])
            self.assertLessEqual(set(p["needs"]), needs, p["id"])
            self.assertIn(p["density"], ("low", "medium", "high"), p["id"])
            self.assertTrue(p["summary"], p["id"])

    def test_every_content_kind_has_a_pattern_that_needs_nothing_exotic(self):
        # So a project with no images, notes, or second language can still be dealt a pattern for any kind of section.
        for kind in DATA_JSON["content_kinds"]:
            plain = [p for p in DATA_JSON["patterns"] if p["kind"] == "section" and kind in p["suits"] and not p["needs"]]
            self.assertTrue(plain, f"no pattern for {kind!r} that works without extra assets")

    def test_gallery_has_an_honest_option_without_images(self):
        plain = [p["id"] for p in DATA_JSON["patterns"] if "gallery" in p["suits"] and not p["needs"]]
        self.assertIn("specimen-grid", plain)

    def test_enough_hero_options_exist_without_an_object(self):
        plain = [p["id"] for p in DATA_JSON["patterns"] if p["kind"] == "hero" and not p["needs"]]
        self.assertGreaterEqual(len(plain), 3)

    def test_in_page_links_point_at_real_headings(self):
        anchors = {github_anchor(f"{v['name']} (`{k}`)") for k, v in PATTERNS.items()}
        links = re.findall(r"\]\(#([a-z0-9-]+)\)", DOC_TEXT)
        self.assertTrue(links)
        for target in links:
            self.assertIn(target, anchors, f"broken in-page link #{target}")


@unittest.skipIf(sync_playwright is None, "Playwright is not installed")
class SkeletonsRender(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls._pw = sync_playwright().start()
        cls._browser = cls._pw.chromium.launch()
        cls.tokens = TOKENS.read_text(encoding="utf-8")

    @classmethod
    def tearDownClass(cls):
        cls._browser.close()
        cls._pw.stop()

    def page_for(self, pattern: dict) -> str:
        base = ("body{margin:0;background:var(--color-bg);color:var(--color-ink);"
                "font:var(--step-0)/var(--leading-body) var(--font-text)}")
        return ('<!doctype html><html lang="en"><head><meta charset="utf-8">'
                '<meta name="viewport" content="width=device-width, initial-scale=1"><title>t</title>'
                f'<style>{self.tokens}\n{base}\n{pattern["css"][0]}</style></head>'
                f'<body><main>{pattern["html"][0]}</main></body></html>')

    def test_every_skeleton_renders_without_overflow_or_errors(self):
        script = """() => ({ sw: document.documentElement.scrollWidth, iw: window.innerWidth,
            text: document.body.innerText.trim().length,
            off: Array.from(document.querySelectorAll('main *')).filter((e) => {
              const r = e.getBoundingClientRect(); const cs = getComputedStyle(e);
              return r.width > 0 && cs.position !== 'fixed' && r.right > window.innerWidth + 1
                && !e.closest('.visually-hidden'); })
              .slice(0, 3).map((e) => e.tagName.toLowerCase() + '.' + (typeof e.className === 'string' ? e.className : '')) })"""
        for pid, pattern in PATTERNS.items():
            for width in (320, 768, 1440):
                page = self._browser.new_page(viewport={"width": width, "height": 800})
                errors = []
                page.on("pageerror", lambda e: errors.append(str(e)))
                page.on("console", lambda m: m.type == "error" and errors.append(m.text))
                page.set_content(self.page_for(pattern))
                page.wait_for_timeout(50)
                m = page.evaluate(script)
                page.close()
                self.assertEqual(errors, [], f"{pid} at {width}px: {errors}")
                self.assertLessEqual(m["sw"], m["iw"] + 1, f"{pid} overflows sideways at {width}px: {m['off']}")
                self.assertGreater(m["text"], 0, f"{pid} rendered no text at {width}px")


if __name__ == "__main__":
    unittest.main()
