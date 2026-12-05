# Design Research

## Reference discovery

Use design galleries as discovery tools, not as templates.

Suggested sources:
- Awwwards: https://www.awwwards.com/websites/
- SiteInspire: https://www.siteinspire.com/
- Site of Sites: https://www.siteofsites.co/
- Curated: https://curated.design/
- Land-book: https://land-book.com/
- Recent: https://recent.design/
- Minimal Gallery: https://minimal.gallery/
- Landingfolio: https://www.landingfolio.com/
- SaaS Landing Page: https://saaslandingpage.com/
- Lapa Ninja: https://www.lapa.ninja/
- Framer YC startups: https://www.framer.com/startups/ycombinator

## How to research

1. Understand the project and identify what needs inspiration.
2. Search across multiple sources and categories.
3. Open the actual websites. A gallery page (a listing, or a gallery's page about one site) is where you find a reference, not the reference itself.
4. Capture specific observations: typography, composition, navigation, transitions, product storytelling, or responsive behavior.
5. Explain why each observation is relevant.
6. Adapt the underlying idea to the project's brand and content.
7. Avoid copying a site's complete composition, distinctive assets, or identity.

## Reference evaluation

For each useful reference, consider:
- What makes it memorable?
- What does it communicate especially well?
- Which design technique is worth learning from?
- Would that technique fit this project's audience and product?
- How could it be adapted without imitation?

## What each tool can see

- **Web search** finds candidates. Snippets and thumbnails are not an inspection.
- **Web fetch** returns a page's text, usually without its styles or images. It can show content, structure, and copy. It cannot show typography, colour, spacing, or layout, so never fill `Observed` with fonts or colours from fetched text.
- **`<skill>/scripts/analyze_site.py`** renders the page in a real browser and measures what a visitor sees. Use it whenever a shell with Python and Playwright is available, on two or three of the real sites you chose.
- **A browser** you can drive shows everything, including interaction.

In the [Plan B batch](https://github.com/ibaurr/world-class-website-design/blob/main/evals/pilots/plan-b/README.md), builders that only fetched pages said themselves that they could not see type or colour, and five of nine fetched gallery pages instead of sites.

## Measuring a reference

Looking at a page tells you what it feels like; measuring it tells you what makes it feel that way. Use `<skill>/scripts/analyze_site.py` to capture one rendered page:

```bash
pip install playwright && python3 -m playwright install chromium   # once
python3 <skill>/scripts/analyze_site.py https://example.com --out teardown/example
python3 <skill>/scripts/analyze_site.py https://example.com --out teardown/example-rm --reduced-motion
```

Run it from the project folder, so `teardown/` is kept with the project, not in `/tmp` or a scratch folder. A measurement whose output is gone cannot be checked: in [Plan C](https://github.com/ibaurr/world-class-website-design/blob/main/evals/pilots/plan-c/README.md) two of nine builders said they measured references and kept nothing, so their claims could not be told from invention. `python3 <skill>/scripts/check_report.py report.md --project <folder>` warns when a report says it measured and the folder holds no `teardown.md`.

It writes `teardown.md`, `teardown.json`, and screenshots at successive scroll depths. The report covers the type scale and fonts, text and background colors, vertical rhythm and gaps, CSS transition timing and easing, detected libraries (GSAP, Lenis, Three.js, and others), WebGL canvases, and page structure.

How to use the output:

- Cite specific measurements in the `Observed` column (for example, "display type 96px, line height 0.95, tracking -0.03em"), and only what the report or your own viewing supports. For every measured reference, name its display and text fonts and its main colours.
- If a site will not load, blocks the headless browser, or shows only a cookie wall, choose another site rather than reporting the failure as an observation.
- Open the screenshots and look at them. Numbers show the system; screenshots show whether it works.
- Run once with `--reduced-motion` to see what the site does for users who ask for less motion.
- The script is for one page load as a normal browser would make it. Run it only on pages you are entitled to view, and do not use it to harvest assets or copy.

What it cannot see: motion defined in JavaScript (GSAP tweens, Lenis settings, shaders) appears only as a detected library and in screenshots, not as durations or easings. Cross-origin stylesheets are unreadable, so some CSS facts may be undercounted, and the report says so. Treat missing data as "not measured", never as "absent".

If Playwright or a browser cannot be installed, fall back to manual inspection, and say that no measurement was taken.

## Research integrity

Do not claim to have visited or inspected a page if browser access was unavailable. Search snippets and thumbnails are not equivalent to inspecting the live experience. Do not reproduce copyrighted assets or distinctive site designs wholesale.

## Required reference-comparison table

Before writing a new design or implementing a redesign, report a compact table based on 2–4 references actually inspected. Do not turn this into a long inspiration dump. The table must explicitly distinguish evidence, adaptation, and rationale.

| Reference (URL) | Observed | Adapted | Why |
| --- | --- | --- | --- |
| Actual visited source | Specific typography, composition, navigation, or interaction observed | The distinct implementation idea for this project (not a clone) | How it supports the audience, task, and brand |

For each row, use the URL of the site itself, not of a gallery page about it, and mark whether the row was measured with `analyze_site.py` (name its `teardown/<name>` folder) or only read. Avoid vague praise such as "modern" or "clean"; describe observable attributes. Never present guessed interactions as if tested.

**When browsing is unavailable:** This means no web search tool, no web fetch tool, no browser, and no shell with network access. If any one of them works, browsing is available and the research is required. State "No external reference verified" and which tool was missing. Use local screenshots, existing pages, or supplied materials if present, label them as local/brief-supplied, and never fabricate external browsing. If there are no usable references, say so and proceed from the project brief.
