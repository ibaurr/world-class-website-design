#!/usr/bin/env python3
"""Keep recipe code blocks identical to the demo pages that are browser-tested.

Each recipe `references/recipes/<name>.md` pairs with `references/recipes/demos/<name>.html`.
A demo marks the reusable code with region markers:

    <!-- recipe:head --> ... <!-- /recipe:head -->      (HTML in <head>)
    <!-- recipe:html --> ... <!-- /recipe:html -->      (HTML in <body>)
    /* recipe:css */     ... /* /recipe:css */          (inside <style>)
    /* recipe:js */      ... /* /recipe:js */           (inside <script>)

The Markdown holds a fenced block wrapped in the same markers:

    <!-- recipe:css -->
    ```css
    ...
    ```
    <!-- /recipe:css -->

Usage:
    python3 scripts/sync_recipes.py            # check; exit 1 on drift
    python3 scripts/sync_recipes.py --write    # rewrite Markdown blocks from the demos
"""
from __future__ import annotations

import argparse
import re
import sys
import textwrap
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RECIPES = ROOT / "references" / "recipes"
DEMOS = RECIPES / "demos"
FENCE_LANG = {"head": "html", "html": "html", "css": "css", "js": "js"}

_OPEN = r"(?:<!--|/\*)\s*recipe:(?P<key>[a-z]+)\s*(?:-->|\*/)"
_CLOSE = r"(?:<!--|/\*)\s*/recipe:(?P=key)\s*(?:-->|\*/)"
DEMO_REGION = re.compile(_OPEN + r"(?P<body>.*?)" + _CLOSE, re.S)
MD_REGION = re.compile(
    r"(?P<open><!-- recipe:(?P<key>[a-z]+) -->\n)(?P<body>.*?)(?P<close>\n<!-- /recipe:(?P=key) -->)", re.S
)


def extract_regions(html: str) -> dict[str, str]:
    """Return {key: dedented code} for every marked region in a demo page."""
    regions: dict[str, str] = {}
    for m in DEMO_REGION.finditer(html):
        key = m.group("key")
        if key in regions:
            raise ValueError(f"duplicate recipe region: {key}")
        if key not in FENCE_LANG:
            raise ValueError(f"unknown recipe region: {key}")
        regions[key] = textwrap.dedent(m.group("body")).strip("\n")
    return regions


def render_block(key: str, code: str) -> str:
    return f"```{FENCE_LANG[key]}\n{code}\n```"


def sync_markdown(md: str, regions: dict[str, str]) -> tuple[str, list[str]]:
    """Replace every marked block in `md` with the demo's code.

    Returns (new_markdown, problems). A problem is a region the Markdown lacks,
    a Markdown block with no matching demo region, or nothing to report.
    """
    problems: list[str] = []
    seen: set[str] = set()

    def swap(m: re.Match) -> str:
        key = m.group("key")
        seen.add(key)
        if key not in regions:
            problems.append(f"markdown has recipe:{key} but the demo does not")
            return m.group(0)
        return m.group("open") + render_block(key, regions[key]) + m.group("close")

    new_md = MD_REGION.sub(swap, md)
    for key in regions:
        if key not in seen:
            problems.append(f"demo has recipe:{key} but the markdown does not")
    return new_md, problems


def recipe_pairs() -> list[tuple[Path, Path]]:
    """(markdown, demo) for every recipe; the README index is not a recipe."""
    return [(md, DEMOS / f"{md.stem}.html") for md in sorted(RECIPES.glob("*.md")) if md.stem != "README"]


def run(write: bool) -> list[str]:
    """Check (or rewrite) all recipes. Returns a list of human-readable problems."""
    problems: list[str] = []
    for md_path, demo_path in recipe_pairs():
        rel = md_path.relative_to(ROOT).as_posix()
        if not demo_path.is_file():
            problems.append(f"{rel}: missing demo {demo_path.relative_to(ROOT).as_posix()}")
            continue
        try:
            regions = extract_regions(demo_path.read_text(encoding="utf-8"))
        except ValueError as exc:
            problems.append(f"{demo_path.name}: {exc}")
            continue
        if not regions:
            problems.append(f"{demo_path.name}: no recipe regions found")
            continue
        old = md_path.read_text(encoding="utf-8")
        new, issues = sync_markdown(old, regions)
        problems += [f"{rel}: {i}" for i in issues]
        if new != old:
            if write:
                md_path.write_text(new, encoding="utf-8")
                print(f"updated {rel}")
            else:
                problems.append(f"{rel}: code blocks differ from {demo_path.name} (run sync_recipes.py --write)")
    return problems


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--write", action="store_true", help="rewrite markdown code blocks from the demos")
    args = ap.parse_args(argv)
    problems = run(args.write)
    for p in problems:
        print(f" - {p}")
    if problems:
        return 1
    print("Recipes in sync." if not args.write else "Done.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
