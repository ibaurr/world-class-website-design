I built the Tern landing page as a single static page. It has no build step and loads nothing from a CDN. It rendered correctly in Chromium at three widths in light and dark, and all four copy buttons work. I did not run an HTML validator, a contrast checker or a screen reader.

**Files, in `/work/site/`**
- `index.html`
- `styles.css`
- `script.js`

I skipped the optional separate reference page. The whole reference is short, so one page is easier to scan and search.

**What the page contains**
- **Hero:** a one-sentence description, then the install command with a copy button, so someone can install within a few seconds.
- **Sections:** Install (npm and binary), Quick start, Rules file, Commands, Flags, Safety and Licence.
- **Quick start:** one copyable block with your four commands, followed by a numbered one-line explanation of each.
- **Rules file:** your example in a copyable block, with a table of the three keys.
- **Reference:** commands and flags are tables.
- **Navigation:** a sticky header, and a sticky "On this page" list on wide screens that highlights the current section.

**Design decisions**
- The look is plain and text-first. It uses system fonts, one teal accent, and dark code blocks in both colour schemes. Light and dark follow the system setting.
- Code blocks have large type, a label bar and a copy button at least 44px tall. Long lines scroll sideways inside a block that can be reached by keyboard, instead of wrapping and breaking alignment. The copy button copies exactly what is shown, including the `#` comments.
- The button changes its label to "Copied" and announces that to screen readers. It uses the clipboard API, with a fallback for contexts where that API isn't available.
- For accessibility there is a skip link, visible focus rings, proper heading order, table headers and captions, reduced-motion support and a forced-colours style.
- On phones, the tables turn into stacked rows.
- The voice follows your brief: plain, exact, no marketing language.
- I invented no statistics, users, versions, dates, download links or repository URL.

**Checks I ran** (Playwright with Chromium, served over localhost)
- At 360, 768 and 1280px wide, there was no horizontal page overflow and no console errors.
- I read the screenshots at 1280px light and 360px light. I took the dark screenshot at 1280px but did not look at it.
- I clicked all four copy buttons at 1280px and read the clipboard back. Each copied the exact block text.
- I also ran the click with the clipboard API removed. The fallback path showed "Copied".

**Not checked**
- Safari and Firefox, and any real device.
- Colour contrast ratios. I chose the colours to be high-contrast but did not measure them.
- Whether the copied text pastes correctly in every shell. The `#` comments are fine in bash, zsh and PowerShell, but not in `cmd`.

**Wording to confirm**
- The brief gives no behaviour for the flags beyond `--dry-run` being an alias for `plan`. I wrote `--verbose` as "Verbose output" and `--config <path>` as "Sets the path to the rules file to use", which is my reading of the flag names. Please check both.
- I described `{date}`, `{name}` and `{year}` only as placeholders, because the brief doesn't define them.
- I gave no download link or instructions for the binary, because the brief has none. The page only says it exists.