I built the Tern landing page as a static site in `/work/site/` (`index.html`, `styles.css`, `main.js`). It uses no build step, no CDN and no external fonts. The automated checker passes 30 checks with 1 warning, and the copy buttons work in headless Chromium. I did not look at dark mode, the 768px layout or the reduced-motion state myself. I did not research reference sites.

## What I built
One page, ordered by what a reader needs first:

1. **Hero:** the one-line description, the install command with a copy button, and the example `tern.rules` file.
2. **01 Quick start:** the four commands (`init`, `plan`, `apply`, `undo`), each with its own copy button.
3. **02 The rules file:** the example file and what each key does, with a note on `tern explain <file>`.
4. **03 Safety:** the two guarantees, side by side. `plan` never touches files, and `apply` always writes an undo log first.
5. **04 Reference:** a commands table and a flags table.
6. **Footer:** MIT licence and supported platforms.

The page contains only the supplied facts. There are no statistics, versions, dates, users or repository URL. I wrote short explanations of each rules key and flag around those facts; for example, I described `--verbose` as printing more detail, and I described `{date}`, `{name}` and `{year}` only as placeholders filled in per file. Please check those wordings against how Tern really behaves.

## Design decisions
- **Direction:** a printed manual rather than a "dev tool" site. The ground is warm paper in light mode, with a dark-slate variant under `prefers-color-scheme`. Sections are numbered and separated by hairline rules, and there are no cards or gradients. The ambition level is restrained, with no signature moment.
- **Obvious choice I rejected:** a dark terminal-style page with neon accents and monospace everywhere. Only the code blocks are dark and monospace here.
- **Type:** serif headings for the manual feel, system sans for body text, and a monospace stack for code. System font stacks mean nothing is fetched, but the look varies by operating system.
- **Layout:** each section has a different structure: a two-column hero, ruled rows, a sticky heading beside content, two columns divided by a line, and tables. On mobile everything stacks, and the tables scroll sideways inside their own box.
- **Copy buttons:** they use the clipboard API and fall back to the older `execCommand` copy, and they show "Copied" or "Failed" on the button. The same message goes to a screen-reader live region. Without JavaScript the buttons are hidden and the text stays selectable.
- **Motion:** smooth anchor scrolling only when reduced motion is not requested, using the browser's own scrolling. There are no scroll libraries or animations.
- **Other accessibility choices:** a skip link, visible focus rings, scrollable code and table regions that can take keyboard focus, and a nav highlight for the current section.

## Checks I actually ran
- **Automated checker** (`evals/check_site.py`): the checker covers overflow at 320, 768 and 1440 pixels, semantics, contrast, keyboard focus, content without JavaScript, reduced motion, and links. 30 passed and 0 failed. It first caught sideways scrolling at 320px, which I fixed and re-ran.
- **Copy buttons in headless Chromium:** all 7 buttons put the exact expected text on the clipboard, including the three-line rules file with real line breaks. Keyboard activation (Enter) worked, and so did the fallback path with the clipboard API removed. There were no console errors.
- **Screenshots:** I viewed full-page screenshots at 1280px and 390px, and the layout looks right. That is how I spotted `--dry-run` splitting across two lines, which I fixed with no-wrap styling. After that fix I re-ran only the checker, not the screenshots.

## Not verified or still open
- **Touch-target warning:** the checker flags one 59×23px control on a phone. I did not identify it. It is probably the offscreen skip link, but that is a guess.
- **Dark mode:** I did not check it visually, and the checker only covers the light theme as far as I know.
- **Browsers and devices:** I tested Chromium only. I did not test Safari, Firefox, a screen reader, or real touch input.
- **Reference research:** no external reference sites were inspected, and I did not run the design-divergence step. The direction is my own reasoning from the brief.
- **Hero example:** the rules-file example appears twice, in the hero and in section 02. That is deliberate, but you may want to cut one.
- **Binary download:** the brief gave no download link, so the page says only that a single binary is available.