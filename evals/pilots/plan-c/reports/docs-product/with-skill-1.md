The Tern landing page is built as a single static page, `site/index.html`, with `styles.css` and `main.js`. There is no build step and no external libraries. Fonts come from Google Fonts. The site checker reported 33 passed, 0 warnings, 0 failed, and the copy buttons work in headless Chromium. I did not test other browsers or real devices, or hand-test with a screen reader.

## What's on the page
- **Hero:** the one-line description and the install command with a copy button, followed by a five-row command index that links down to the reference.
- **Quick start:** the four commands, copyable.
- **Rules file:** the example, copyable, with a line-by-line gloss.
- **Safety:** three columns, one each for `plan`, `apply` and `undo`.
- **Reference:** commands as open `<details>` items, and a flags table.
- **Footer:** an MIT-licence band and a large footer wordmark.

## Design decisions
- **Direction:** I kept the direction the divergence script dealt (seed 1800259597, Direction C) with no override. The obvious default I would have reached for was a light docs theme in Inter with a purple or blue accent.
  - Type is Fragment Mono for display and Rethink Sans for text.
  - Colour is a dark tinted ground with a muted saffron accent.
- **Ambition and idea:** restrained, with no signature moment. The idea is that the command list is the hero, so a reader sees the tool's whole surface and can start in about 30 seconds.
- **Layout:** hairline rules instead of cards, an index list, ruled columns, a disclosure list and a band. Neighbouring sections use different layouts.
- **Copy buttons:** each is at least 44px, with an `aria-live` status message, and a fallback for pages not served over HTTPS. The `$` prompt is left out of what gets copied.
- **Motion:** native smooth scrolling only when reduced motion isn't requested. Hover transitions are small, and nothing is hidden behind animation.

## Reference comparison

| Reference | Observed | Adapted | Why |
|---|---|---|---|
| bun.sh/docs (measured) | Archivo 800 headings, Martian Mono code, `#0a0a0a` and `#ffffff` backgrounds, 16.5px body at 1.75 line height | Mono for code and display, generous line height | Code should be legible and take visual priority |
| docs.astral.sh/uv (measured) | Roboto and Roboto Mono, 16px body at 1.6 line height, 1220px max width, purple and teal accents | Install placed at the very top, wide content measure | uv is a close comparison for a CLI that installs from a package manager |
| tailwindcss.com/docs/installation (measured) | Inter with Plex Mono, 14px UI text, mono uppercase 12px labels, 0.1em tracking | Small uppercase mono labels for section headers | Compact, scannable structure |

The three sites were measured with `scripts/analyze_site.py`, but I only read their numbers, not their screenshots. I used none of their layouts, copy or assets. The design galleries listed in the skill were not browsed.

## Checks actually run
- **Site checker:** `evals/check_site.py` covers overflow at 320, 768 and 1440px, semantics, contrast, keyboard focus, content without JavaScript, reduced motion, links and page structure.
- **Copy buttons:** a Playwright script clicked all three and read back the clipboard. It also exercised the fallback path. The fonts loaded, and there were no console errors or failed requests.
- **Screenshots:** I looked at the desktop and 375px mobile renders. I tightened the heading width after seeing it wrap badly.

## Limits and judgment calls
- **Skip link:** my scripted test of the skip link didn't confirm it, because focus wasn't at the top of the page when I pressed Tab. The checker's keyboard check passed.
- **No download link:** there is no link for the standalone binary, because none was provided. The page says only that it exists.
- **Interpreted wording:** I wrote the `--verbose` ("Verbose output") and `--config <path>` ("a path to the configuration (rules) file") descriptions myself, because the brief gives only the names. I left the placeholders `{date}`, `{name}` and `{year}` unexplained, because the brief doesn't define them.
- **Not invented:** I added no statistics, users, version numbers, dates or repository URL.