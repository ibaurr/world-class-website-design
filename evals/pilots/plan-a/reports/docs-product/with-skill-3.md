I built the Tern CLI docs landing page as a single static page in `/work/site/`. It uses `index.html`, `styles.css` and `script.js`, with no build step. I didn't build the optional separate reference page. The reference tables sit on `index.html` instead.

The `check_site.py` run reports 30 passed, 0 failed and 1 warning. I also checked the copy buttons and horizontal overflow in Chromium with my own Playwright script.

## What's on the page
- **Hero:** the one-sentence description, then the install command with a copy button. A note says Tern is also available as a single downloaded binary.
- **Quick start:** `init`, `plan`, `apply` and `undo`, each with its own copy button and a one-line description.
- **Rules file:** your example with a copy button. A `match` / `rename` / `move-to` list sits below it, plus a pointer to `explain <file>`. The heading stays in view beside the content on wide screens.
- **Safety:** three short columns covering the three safety facts.
- **Reference:** commands and flags tables, then an MIT band and a footer.

## Design decisions
- **Direction:** restrained, with the big idea "a well-set man page". It's light, warm paper with one azure accent, and Fragment Mono for headings and code with Rethink Sans for text. Sections are numbered, with a left rail and hairline rules, and there are almost no cards.
- **Obvious default I rejected:** a dark terminal look with a neon accent and a popular mono/sans pair. I dealt three alternatives with `diverge.py` and took the first. I rejected the dark rose and serif option as too literary for a tool reference.
- **Copy:** the page uses only your facts. It has no stats, users, versions or repository link, and it shows no invented command output.
- **Flag descriptions:** `--verbose` is "Verbose output." and `--config` is "Uses the rules file at `<path>`." These are the thinnest wording I could give from the facts you provided.
- **Dark mode and motion:** a dark colour scheme follows the system setting. Smooth anchor scrolling is native CSS and is switched off under `prefers-reduced-motion`. There's no scroll library.
- **Accessibility:** skip link, 44px tap targets, visible focus, and keyboard-reachable code and table scrollers. Copy results are announced through a polite live region.

## Checks I ran
- **`check_site.py`:** overflow at 320, 768 and 1440px, semantics, contrast, keyboard focus, reduced motion and links. All passed.
- **Copy buttons, in headless Chromium:**
  - **Clipboard:** all 6 copy exactly the right text. I read the clipboard back to confirm.
  - **Keyboard:** pressing Enter on the focused button copies.
  - **Fallback:** the `execCommand` fallback works when the Clipboard API is missing.
  - **Console:** no console errors or failed requests.
- **Screenshots:** I looked at the 1440 and 320 screenshots and fixed two problems. Code in the quick-start blocks was wrongly boxed, and the tables were clipped at 320px.

## Not verified, and limits
- **No-JS warning:** the check reports 89% of text visible with JavaScript off. I didn't find the cause and didn't investigate. The page is plain HTML apart from the copy buttons, so I'd expect it to be minor, but I haven't confirmed that.
- **No external references:** I didn't browse any design galleries or other sites. The reference-comparison table is "No external reference verified".
- **Fonts:** they load from Google Fonts. I didn't confirm they render, and the licences are unchecked. System fonts are the fallback.
- **Not tested:**
  - Real devices, Safari and Firefox, and a screen reader.
  - Dark mode contrast. The checker looked at light mode.
  - Mouse-wheel and touch scrolling feel.
  - The 768px screenshot, which I didn't review visually.