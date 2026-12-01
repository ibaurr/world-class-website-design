I built Tern's landing page as a single static page: `site/index.html`, `style.css` and `script.js`. It uses no libraries, no build step and no network requests. I did not build the optional separate reference page. The commands and flags tables sit in a "Reference" section on the same page.

## Page structure
1. **Hero:** a one-sentence statement and the install command, which can be copied. The command and its copy button are above the fold, with "Also available as a single downloaded binary." under it.
2. **Quick start:** four rows, one per command, each with its own copy button. A fifth block holds all four commands, with their comments, for copying at once.
3. **Rules file:** the example rules file, with the three keys explained. A note points to `tern explain <file>`.
4. **See the sequence:** a keyboard-operable tab view (`plan`, `apply`, `undo`) using made-up file names. The page labels it "Illustration only … not captured tool output."
5. **Reference:** commands and flags tables.
6. **Safety and MIT footer:** the safety section states only the two provided facts.

## Design decisions
- **Direction:** restrained, like a printed field manual rather than a dark terminal with a green accent. It has a warm paper background, a serif for headings, monospace for code, and one tern-bill vermilion accent. Dark mode follows the system setting.
- **Big idea:** "plan before apply." The page follows the order of the tool: install, `init`, `plan`, `apply`, `undo`.
- **Fonts:** system font stacks only, so nothing is downloaded and nothing can fail to load.
- **Layout:** the sections alternate between ruled rows, a sticky heading beside code, tabs, tables, and large pull statements. There are no card grids.
- **Scrolling and motion:** scrolling is native, with `scroll-behavior: smooth` turned off under reduced motion. I added no scroll library and no scroll animation.
- **Copy buttons:** JavaScript adds them, so there are no dead buttons if it is off. They copy without the decorative `$ ` prompt. They use the clipboard API with a fallback, show "Copied" or "Copy failed", and announce the result to screen readers.
- **Narrow screens:** the copy button drops below the code so it never covers the command.
- **Facts:** I added no statistics, users, versions, dates or repository URL. The rules keys are described only as far as the brief supports. I did not define what `{date}`, `{name}` and `{year}` expand to.

## Checks I ran
- **Skill checker** (Playwright, `evals/check_site.py`): 31 passed, 0 warnings, 0 failed on the final run. It covers overflow at 320, 768 and 1440 px, semantics, contrast, keyboard focus, content without JavaScript, reduced motion, links and touch targets.
- **Fixes it caused:** it found footer-wordmark contrast, 320 px sideways scroll and a small tap target. I fixed these and re-ran it.
- **Copy button:** in headless Chromium I clicked the install button and the four-command button and read the clipboard back. It held exactly `npm install --global tern-cli`, and the four-command block with its comments.
- **Tabs:** clicking `apply` showed that panel and hid the other, and ArrowRight moved focus to `undo`.
- **Console:** no console or page errors.
- **Visual review:** I looked at the 390 px full-page screenshot and a 1440 px screenshot.

## Not done
- **External research:** none. I did no web research on reference sites, so there is no reference-comparison table. No external reference was verified.
- **Browsers and devices:** I tested only headless Chromium, on no real device and no Firefox or Safari. Fallback clipboard behaviour on plain `http://` is untested.
- **Screen readers:** I tested none. Accessibility checks were limited to what the checker and my keyboard test cover.
- **Not exercised:** I did not test mouse-wheel or trackpad scrolling, or touch input.
- **Last screenshot:** I did not view the final 390 px screenshot after the last CSS fix. The test confirmed only the one non-command block still scrolls sideways. The checker passed.
- **Illustration names:** the `IMG_001.jpeg` names in the sequence demo are invented, which the page says.