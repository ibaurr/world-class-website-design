I built the Tern landing page as a single static page in `/work/site/` (`index.html`, `styles.css`, `main.js`). It uses no build step and no JS libraries, and fonts load from Google Fonts with system fallbacks. The automated check script passes with 0 failures, but I did not run it after my last two CSS tweaks (wrapping install text on narrow screens, tighter section headers on mobile). The copy-button test also predates those tweaks, though I re-ran it afterwards and it still passed. I did not re-inspect the final mobile layout by eye.

## What I built
- **First screen:** the headline, a one-line description, the `npm install --global tern-cli` command with a copy button, and the four quick-start steps. The page mentions the single downloaded binary but has no link, because the brief gave no URL.
- **Reference sections:** the rules file (the example plus a plain breakdown of `match`, `rename` and `move-to`), a table of the five commands, a table of the three flags, and a safety band.
- **Footer:** a large `tern` wordmark, the MIT licence, and the three platforms.
- **Facts:** only the brief's facts appear. There are no numbers, users, versions, dates or repository link. I also left out sample `tern plan` output, because the brief gives no output format.

## Design decisions
- **Direction:** restrained and literary. Body text is Literata, code and labels are Azeret Mono, and the ground is paper-toned with a deep teal accent. It switches to a dark palette automatically.
- **Layout:** neither font is in the top-100 popular list. The page uses ruled lines and tables rather than cards.
- **Copy buttons:** each quick-start command has its own button, and I did not build one that copies all four. Pasting them together would run `apply` and then immediately `undo`.
- **Rules breakdown:** it describes `rename` and `move-to` only in terms of the example. I did not define what `{date}` and the other placeholders produce.
- **`--verbose` and `--config`:** the brief gives no descriptions, so I wrote "Prints more detail while a command runs" and "Uses the configuration at `<path>`". Please check those two lines.
- **Motion:** smooth anchor scrolling only when reduced motion isn't requested, plus a short colour change on the copy button. I added no scrolling library and no pinned sections.

## Checks I ran
- **Automated check script:** it reports 31 passed and 0 failed. It covers overflow at 320, 768 and 1440 px, semantics, contrast, keyboard focus, content without JavaScript, reduced motion, and links. It found overflow at 320 px and two contrast failures on code blocks, which I fixed and re-ran.
- **Copy buttons:** in headless Chromium I clicked all six and read the clipboard back. Each one copied exactly the text shown, with no extra characters or comments. Pressing Enter on a focused button also copies.
- **Console:** no errors.
- **Screenshots:** I looked at one desktop and one 390 px mobile screenshot, taken before the last two CSS tweaks.

## Not checked
- Firefox, Safari, and real mobile devices.
- A real screen reader. I added a status announcement, an ARIA label on each code block, and a skip link, but did not hear them read out.
- The clipboard fallback for non-HTTPS pages, and the web fonts loading, since the test ran from a local file.
- The reference-comparison table: I did not produce one. The "Observed" notes below come from text-only page fetches, which showed no colours or fonts, so they are partly inferred from page structure. I did not run the skill's site-analysis script.

| Reference | Observed | Adapted | Why |
|---|---|---|---|
| ripgrep.dev | Per-command code blocks with a language label and Copy button; short `#` comments | One copy button per command | Easy to try each step |
| bun.sh/docs/installation | Dense reference layout with plain tables | Ruled tables for commands and flags | Easy to scan |
| Local `diverge.py` draw, seed 11 | Ruled columns, spec table, band, finale footer (Direction B) | Used those section patterns | Fits a docs-led page |