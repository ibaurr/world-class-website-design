I built the Tern landing page as a static site in `/work/site/`: `index.html`, `styles.css` and `script.js`. It has no build step and loads nothing from a CDN. I ran two browser checks, described below, and did not run an accessibility audit.

**What's on the page**
- The hero has a one-line description and the install command with a copy button, so a reader can install within seconds.
- Sections follow in task order: Install, Quick start, Rules file, Commands, Flags, Safety. A sticky top nav links to each.
- Quick start shows the four commands exactly as given, then one line per step.
- The rules example sits next to a short key reference for `match`, `rename` and `move-to`.
- Commands and Flags are tables.
- Safety lists the three guarantees from the brief.
- The footer states the MIT licence and that Tern is fictional.

**Design decisions**
- **Single narrow column:** the width is about 46rem, with no cards, hero art or marketing copy, to fit "restrained, content-dense" and the brief's no-marketing voice.
- **Colours and fonts:** light and dark themes follow the system setting, and fonts are system fonts.
- **Facts only:** I invented no download counts, versions, users or repository URL. The binary is mentioned without a link because none was provided. For the placeholders `{date}`, `{name}` and `{year}` I only say they are placeholders, since the brief doesn't define them.
- **Copy buttons:** `script.js` adds them to each code block, so without JavaScript the page shows plain readable code instead of a dead button. Each button has a descriptive accessible label, and a live region announces "Copied" or "Failed". If the Clipboard API isn't available (for example on `file://`), it falls back to `execCommand`.
- **Accessibility:**
  - There is a skip link, and the page uses semantic landmarks and heading order.
  - Tables have `<th scope>` cells and hidden captions.
  - Code blocks and table wrappers are keyboard-scrollable, with visible focus rings, and the sticky header doesn't hide anchor targets.
  - Animation is reduced when the system asks for it.
  - The layout is responsive, and wide tables scroll inside their own container.

**Checks I ran**
- **Browser test:** I used headless Chromium through Playwright, with the page served locally, at 360px and 1280px wide.
  - There were no console or page errors.
  - There was no page-level horizontal overflow.
  - All 4 copy buttons were clicked, and the clipboard contents matched each block.
  - The status message appeared after copying.
- **Screenshot:** I looked at the 360px full-page screenshot, and the layout reads correctly. In that capture the sticky header shows up mid-page, which is how full-page screenshots render it, not a real bug.

**Not checked**
- I did not run a screen reader, an automated audit such as axe or Lighthouse, or a contrast checker. The colour choices are by eye.
- I tested only in Chromium, not Firefox or Safari.
- The 1280px desktop screenshot was captured but I didn't view it. The desktop checks that ran were the script-based ones above.

The hero and the Install section both show the install command. I kept both so the command is available at the top and under its own anchor. Remove one if you'd rather not repeat it.