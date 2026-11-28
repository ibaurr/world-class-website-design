#!/usr/bin/env python3
"""Offline tests for scripts/sync_recipes.py."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sync_recipes as sr  # noqa: E402

DEMO = """<html><head>
<!-- recipe:head -->
<script>document.documentElement.classList.add('js')</script>
<!-- /recipe:head -->
<style>
body { margin: 0 }
/* recipe:css */
    .a { color: red; }
    .b { color: blue; }
/* /recipe:css */
</style></head><body>
<!-- recipe:html -->
<p class="a">hi</p>
<!-- /recipe:html -->
<script>
/* recipe:js */
const x = 1;
/* /recipe:js */
</script></body></html>"""

MD = """# T

<!-- recipe:css -->
```css
stale
```
<!-- /recipe:css -->

text

<!-- recipe:js -->
```js
stale
```
<!-- /recipe:js -->
"""


class ExtractTests(unittest.TestCase):
    def test_regions_are_extracted_and_dedented(self):
        r = sr.extract_regions(DEMO)
        self.assertEqual(set(r), {"head", "css", "html", "js"})
        self.assertEqual(r["css"], ".a { color: red; }\n.b { color: blue; }")
        self.assertEqual(r["js"], "const x = 1;")

    def test_duplicate_region_rejected(self):
        with self.assertRaises(ValueError):
            sr.extract_regions("/* recipe:css */a/* /recipe:css */ /* recipe:css */b/* /recipe:css */")

    def test_unknown_region_rejected(self):
        with self.assertRaises(ValueError):
            sr.extract_regions("<!-- recipe:bogus -->x<!-- /recipe:bogus -->")


class SyncTests(unittest.TestCase):
    def test_blocks_rewritten_from_demo_and_missing_ones_reported(self):
        new, problems = sr.sync_markdown(MD, sr.extract_regions(DEMO))
        self.assertIn("```css\n.a { color: red; }\n.b { color: blue; }\n```", new)
        self.assertIn("```js\nconst x = 1;\n```", new)
        self.assertNotIn("stale", new)
        # The demo has head and html regions the markdown lacks.
        self.assertEqual(sorted(problems), ["demo has recipe:head but the markdown does not",
                                            "demo has recipe:html but the markdown does not"])

    def test_markdown_region_without_demo_region_reported(self):
        _, problems = sr.sync_markdown(MD, {"css": "x"})
        self.assertIn("markdown has recipe:js but the demo does not", problems)

    def test_sync_is_idempotent(self):
        regions = sr.extract_regions(DEMO)
        once, _ = sr.sync_markdown(MD, regions)
        twice, _ = sr.sync_markdown(once, regions)
        self.assertEqual(once, twice)


if __name__ == "__main__":
    unittest.main()
