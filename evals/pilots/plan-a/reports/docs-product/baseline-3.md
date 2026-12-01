I built the Tern landing page as one static page in `site/`, with no build step, no CDN and no external libraries. I checked it in headless Chromium at 375px and 1280px. I did not run an accessibility audit.

**Files:** `site/index.html`, `site/style.css` and `site/script.js`. I skipped the optional reference page because the whole reference fits on one page.

**Page order:** a short intro, then Install, Quick start, Rules file, Commands, Flags and Safety. The install command is the first thing under the intro. The quick start is a copyable block followed by a four-step list. Commands and flags are in tables, and the rules file fields are in a definition list.

**Design decisions**
- **Style:** the page is plain and text-led, with system fonts, one accent colour and a single column about 46rem wide. Dark mode follows `prefers-color-scheme`, and reduced-motion is respected.
- **Navigation:** on wide screens there is a sticky "On this page" list on the right that highlights the current section. On narrow screens it becomes a horizontally scrolling top nav.
- **Code blocks:** the copy button on each block is added by JavaScript, so there is no dead button if scripts are off. It copies the exact block text, comments included, and its label changes to "Copied" for two seconds. Each button has its own accessible name, and a hidden live region announces the result.
- **Mobile:** after seeing the 375px screenshot, I moved the copy button below the code block on narrow screens. At that width it had been covering the end of the install command.
- **Accessibility:** there is a skip link, a visible focus ring, and a heading structure that is labelled by section. Tables use proper header cells and scroll sideways in a keyboard-focusable region on small screens.
- **Content:** I used only your supplied facts. I left out any download URL, repository link, version number, statistics, sample `plan` output or exit codes. Where the brief gave no detail I kept the wording minimal, for example `--verbose` is just "Verbose output."
- **Inferred wording:** I wrote that values in braces in the rules file are "filled in for each file". That is inferred from the example, and I did not define what `{date}`, `{name}` or `{year}` contain.

**Checks I ran**
- `node --check` on `script.js` passed.
- I loaded the page through a local server in headless Chromium at 375px and 1280px. There were no console or page errors and no horizontal page overflow at either width, including after the mobile button change.
- I clicked a copy button in the browser and read the clipboard back. The quick-start text matched exactly, and the button showed "Copied". I also tested the fallback path with the Clipboard API removed, and it reported "Copied".
- I looked at full-page screenshots at both widths. I looked at the 375px screenshot before the button change, and I did not look at it again afterwards.

**Not checked**
- No screen reader testing.
- No automated accessibility audit, and no measured colour contrast ratios.
- No testing in Firefox or Safari.
- No test of the dark theme.
- No test with JavaScript disabled.
- No HTML validator run.
- The "On this page" highlight in the side list was not tested.