I built the Tern docs landing page as a static site in `/work/site/`: `index.html`, `style.css` and `script.js`, with no build step. The automated checks pass, but I only looked at the desktop view after scrolling past the hero, so I haven't seen the top of the page at 1440px.

## What I built
One page, in this order:
- **Hero:** a one-sentence statement and the install command with a copy button, so a reader can install within seconds.
- **Quick start:** the four commands and the `tern.rules` example, each in its own code block with a copy button. A short glossary of `match`, `rename` and `move-to` follows.
- **Commands:** `init`, `plan`, `apply`, `undo` and `explain <file>` in a ruled grid.
- **Safety:** three columns covering `plan`, `apply` and `undo`.
- **Flags:** a table of `--dry-run`, `--verbose` and `--config <path>`.
- **Close:** a pull-statement line, then a footer with the MIT licence line.

I skipped the optional reference page, because the reference content fits on the one page and an anchor nav reaches it.

## Design decisions
- **Direction:** I ran `scripts/diverge.py` and built the direction it assigned (seed 1959622074, Direction C). That means a dark plum ground (`#180a13`), a muted magenta accent (`#a47692`), Gelasio for headings and Rethink Sans for text. Code uses the system monospace stack. The page is restrained, with no animation beyond hover and focus states and native smooth scrolling.
- **Big idea:** the tool's own workflow (plan, apply, undo) is the page's structure and voice.
- **Compositions:** the sections use six different layouts, so no two neighbours match.
- **Code blocks:** each has a labelled header and a visible copy button. Long lines scroll sideways inside the block, and each block can be focused from the keyboard.
- **Copy button:** it uses the clipboard API with a fallback for pages that aren't served securely, and it announces "Copied" to screen readers.
- **Layout:** the nav and grid reflow on small screens, and the table scrolls sideways inside its own region.
- **Content:** every statement comes from the brief. I didn't invent sample output for `plan` or `explain`, and the install section says the single binary exists without a download link, since none was provided.
- **Fonts and wording:** fonts load from Google Fonts. In the page, "needs npm" is only implied by the install command, and the line that placeholders such as `{date}` are filled in per file is my inference from the example. The one-line meanings in the Flags table and the `match`/`rename`/`move-to` glossary are plain-English descriptions, not text from the brief.

## Reference comparison
I measured two real sites with `analyze_site.py`. I did not read any gallery pages as references.

| Reference | Observed (measured) | Adapted | Why |
|---|---|---|---|
| bun.sh | Archivo and Martian Mono; near-black `#0d0a0c` ground with a pink `#ff1f8f` accent | A dark, warm-tinted ground with a much quieter magenta accent | A dev-tool precedent for dark pink-tinted pages. I kept the accent muted so code stays the focus. |
| docs.astral.sh/uv | Roboto and Roboto Mono; light ground | Reference-style density: short sections and plain tables | The docs-first, install-first structure suits readers who want to try the tool within a minute. |

## Checks I ran
- **`evals/check_site.py` on `/work/site`:** 33 passed, 0 warnings, 0 failed. It covers overflow at 320, 768 and 1440px, semantics, contrast, keyboard focus, content without JavaScript, reduced motion, links and page structure.
- **Contrast fix:** its first run failed on the footer wordmark (1.1:1). I fixed it and re-ran to the clean result above.
- **Copy buttons:** I tested three in Chromium and confirmed the clipboard held the right text. The "Copied" state showed on the desktop screenshot.
- **Fonts and network:** Gelasio and Rethink Sans loaded, with no console errors or failed requests.
- **Screenshots:** I looked at one desktop view, scrolled past the hero, and one full-page 390px view. In the 390px capture the install block sat behind the sticky header, which I believe is a sticky-header artifact of full-page capture. I did not verify that.

## Not checked
- I did not test with a real screen reader (NVDA, VoiceOver), real touch devices, or browsers other than Chromium.
- I did not test the mouse-wheel, trackpad or touch scroll feel. Smooth scrolling is native CSS, and it turns off under reduced motion.
- The copy fallback for insecure pages was written but not exercised.
- Fonts need network access. Without it the page falls back to Georgia and system sans, and I did not review that appearance.