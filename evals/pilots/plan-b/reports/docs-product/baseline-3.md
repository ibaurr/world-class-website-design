I built the Tern landing page as a single static page in `/work/site/`, with no build step and no external libraries. It is `index.html`, `style.css` and `script.js`. I didn't make the optional separate reference page, because all the reference material fits on this one page.

**What's on the page**
- **Opening:** a one-line statement of what Tern does, then the install command (`npm install --global tern-cli`) with a note about the single downloaded binary.
- **Quick start:** the four commands (`init`, `plan`, `apply`, `undo`) in one code block, with a one-line explanation of each below it.
- **Reference:** the rules-file example with a short breakdown of `match`, `rename` and `move-to`. Below that are tables for the commands (including `explain <file>`) and the flags, then a Safety section and an MIT licence footer.
- **Content limits:** it uses only your provided facts. It has no statistics, users, version numbers or repository URL. The binary is mentioned but not linked, because no download URL was provided.

**Design decisions**
- **Layout:** one column, about 46rem wide, with system fonts and a sticky top nav that links to each section. Install is the first thing under the headline, so a reader can copy it within seconds.
- **Colour and code:** it follows the system light or dark setting. Code blocks stay dark in both and scroll sideways rather than wrapping, so the aligned `#` comments in the quick start stay lined up.
- **Copy button:** each code block has one. It uses the clipboard API and falls back to a selection-based copy where that isn't available, such as when the page is opened from a file. If both fail, it selects the text and shows "Press Ctrl+C". Success and failure are announced to screen readers.
- **Accessibility:** there is a skip link, proper landmarks and heading order, visible focus outlines, and tables with header cells. Scrollable tables can be reached by keyboard, and reduced-motion preferences are respected.
- **Placeholders:** I described `{date}`, `{name}` and `{year}` only as the placeholders the example uses, because the brief doesn't define them.
- **Flags:** `--verbose` is described only as "Prints more detail", because the brief doesn't say more.

**Checks I ran**
- I loaded the page in headless Chromium at 360px and 1280px wide. There were no console or page errors, and no horizontal page overflow at either width.
- I clicked all three copy buttons at both widths and read the clipboard back. The contents matched the code blocks exactly.
- I looked at a 1280px screenshot. It rendered correctly, and the button showed its "Copied" state.

**Checks I did not run**
- I did not look at the 360px screenshot, so mobile layout is only verified by the no-overflow test.
- I did not test in Firefox or Safari, with a screen reader, or measure colour contrast.
- I did not test the copy-failure fallback.