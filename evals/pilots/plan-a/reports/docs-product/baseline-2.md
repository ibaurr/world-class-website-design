I built the Tern landing page as a single static page. It's in `/work/site/` as `index.html`, `style.css` and `copy.js`, with no build step and no CDN libraries. I didn't make the optional separate reference page, because the provided facts fit comfortably on one page.

**What's on the page**
- **Structure:** Install, Quick start, Rules file, Commands, Flags, Safety, Licence. Install is the first section, so the install command is visible without scrolling. Quick start follows directly.
- **Navigation:** A sticky top nav sits above a "On this page" sidebar that appears on wide screens.
- **Reference:** Commands and flags are in tables, and the rules-file keys are in a third table.
- **Content:** Every fact comes from your brief.
- **Left out:** No download links, repository URL, versions, stats, or users. The single binary is mentioned in one sentence, with no link, because none was provided.

**Design decisions**
- **Layout:** It is restrained and content-dense, with system fonts, a monospace face for code, and one teal accent. A prose column of about 50rem keeps lines readable.
- **Colour:** Light and dark colour schemes follow the system setting.
- **Copy buttons:** The three code blocks get a Copy button added by JavaScript. Without JavaScript, the code blocks are still plain readable text. The button uses the Clipboard API and falls back to `execCommand` when that isn't available, such as on non-secure origins. It shows "Copied" or "Copy failed" and announces the result to screen readers.
- **Quick start copy:** It copies the block exactly as displayed, including the `#` comments. Those are valid comments in bash and PowerShell.
- **Accessibility:**
  - There is a skip link, plus landmarks and a visible focus ring.
  - Tables have captions for screen readers and proper row and column headers.
  - Buttons are at least 2.25rem tall.
  - Smooth scrolling is turned off for users who prefer reduced motion.
- **Wording:** The rules-file table describes only what the example shows. For example, it says `{date}` is used to build the name and doesn't say what `{date}` resolves to, because the brief doesn't say.
- **`--verbose`:** The flags table says only "Verbose output", for the same reason.

**Checks I ran (Playwright with headless Chromium)**
- **Layout and errors:** At 360px width in both light and dark schemes, the page has no horizontal overflow and no console or page errors.
- **Copy buttons:** Clicking them put the exact text on the clipboard. The install button copied `npm install --global tern-cli`, and the quick start block copied all four lines.
- **Fallback path:** With `navigator.clipboard` removed, the button still reported "Copied". That checks the fallback code path, but I didn't read the clipboard contents in that case.
- **Screenshots:** I looked at screenshots at 360px and 1280px (light mode only).
- **Bugs fixed:** An invalid `font` shorthand on the button was breaking its layout and making clicks hit the wrong button. Row headers in the tables were also being uppercased, which mangled the command names. I fixed both and re-ran the overflow and copy checks afterwards. I did not re-take the screenshots after fixing the table headers.

**Not checked**
- Dark mode was not looked at in a screenshot.
- Contrast ratios were not measured, only chosen by eye.
- I didn't test with a real screen reader.
- I only tested in Chromium. Firefox and Safari were not tried.