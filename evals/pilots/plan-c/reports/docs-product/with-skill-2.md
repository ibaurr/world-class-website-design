I built the Tern landing page as a single static page in `/work/site/`: `index.html`, `styles.css` and `copy.js`. There is no build step and no JavaScript libraries. The only external request is the Google Fonts stylesheet for Corben and Onest.

## What's on the page
- **Hero:** the headline and a one-line summary, then step 1 (the `npm install --global tern-cli` command, plus a note that a single downloaded binary is also available) and step 2 (the four quick-start commands). Both have copy buttons.
- **Rules file:** your example rules file, with a plain description of each line and a pointer to `tern explain <file>`.
- **Commands:** all five commands, one per row.
- **Safety:** three short statements, taken straight from your facts.
- **Flags:** `--dry-run`, `--verbose` and `--config <path>` as expandable items.
- **Closing:** a pull-quote and a footer with the MIT licence line.

I used only your facts. There are no stats, users, versions or repository link, and the binary is mentioned without a download link, since none was provided. A few sentences are my own plain-language reading rather than your wording:
- `--verbose` is described only as "turns on verbose output".
- `--config` is described as taking the path to a rules file.
- The rules-file line descriptions explain `match`, `rename` and `move-to` from your example.

## Design decisions
- **Direction:** I ran `scripts/diverge.py` (seed 475615073) and built the direction it assigned, C, with no overrides. It uses Corben for headings, Onest for body text, system monospace for code, a neutral paper ground and a muted magenta accent. The rejected default was a dark terminal-style page with a green accent and a monospace-only look.
- **Ambition:** restrained. The big idea is that the quick-start commands are the hero; the page reads like a manual index, with hairline rules instead of cards. There is no signature moment.
- **Layout:** sections alternate between a split, an index list, ruled columns, disclosure items and a pull-quote, so neighbours differ.
- **Code blocks:** light text on a dark ground, with comments and keys in a lighter tint. They scroll sideways and can be focused from the keyboard. The copy button sits above the code, not over it. I moved it there after the first screenshot showed it covering long lines.
- **Copy button behaviour:** the `$` prompt is drawn with CSS, so it is never copied. If the clipboard API is unavailable, it falls back to the older copy method. If that also fails, it selects the text and tells you to press Ctrl+C. Results are announced to screen readers.
- **Motion:** only native smooth anchor scrolling and short hover transitions. Both are switched off under `prefers-reduced-motion`.
- **Not done:** there is no dark mode, and no separate reference page; the reference content is the Commands and Flags sections on the same page.

## Reference comparison
I rendered and measured two sites with `analyze_site.py`: uv docs and just's manual. I also ran it on ripgrep's GitHub page but did not use it.

| Reference | Observed | Adapted | Why |
|---|---|---|---|
| docs.astral.sh/uv (measured) | Roboto and Roboto Mono. Text black, accent `#6340ac`. The top of the page leads with install and highlights. | Install and try-it come first, with no marketing section above them. | Readers want to run the tool within a minute. |
| just.systems/man (measured) | Open Sans and Source Code Pro, 750px reading width, white ground. Plain numbered sections. | A narrow measure and a numbered, manual-like section sequence. | It keeps the reference easy to scan. |

Neither site's layout, fonts or colours were copied. I didn't use web search or gallery sites.

## Checks I ran
- **Site checker (`evals/check_site.py`):** 32 passed, 0 failed, 1 warning. It covers overflow at 320, 768 and 1440 pixels, semantics, contrast, keyboard focus, content without JavaScript, reduced motion, links and touch targets. I fixed an earlier touch-target warning (the logo and footer links).
- **Remaining warning:** it says the Rules and Commands sections share a layout. I judge this a false positive, because one is a two-column code and notes split and the other is a ruled table. I left it as is.
- **Copy buttons (Playwright, Chromium):** all four buttons copied the right text, including the one inside an expanded Flags item, and the screen-reader announcement fired. Enter on a focused button worked, and so did the fallback with the clipboard API removed. There were no console errors or failed requests.
- **Screenshots reviewed:** 1440 pixel full page and a 390 pixel mobile top.

## Not verified
- I tested only in Chromium, so Safari and Firefox are untested, and I ran no real touch or screen-reader testing.
- On a phone the section nav scrolls sideways, so the last items start off-screen.
- I didn't look at the 320 and 768 pixel screenshots, and I didn't look at the 390 pixel screenshot below the code blocks.
- I haven't checked the page with JavaScript off beyond the automated check, which passed. Without JavaScript the copy buttons are absent, but the content is intact.