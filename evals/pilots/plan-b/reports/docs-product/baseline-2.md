I built the landing page as a static site in `/work/site/`: `index.html`, `style.css` and `copy.js`. It has no build step and loads nothing from a CDN. I didn't make the optional separate reference page, because everything fits on one page. I opened the page in headless Chromium and ran the checks below. I didn't take a screenshot of the layout.

**What's on the page**
- A header with anchor navigation, then the title, a one-line description and the install command.
- Quick start, rules file, commands, flags and safety sections.
- A footer with the MIT licence and a note that Tern is a fictional tool.
- Every fact comes from the brief. There are no statistics, version numbers, repository URL or users.

**Design decisions**
- **Install first:** the install command sits directly under the title, so it can be copied within seconds.
- **Quick start as four steps:** each of `init`, `plan`, `apply` and `undo` has its own code block and copy button. One combined block would run `apply` and then immediately `undo` if pasted whole.
- **Reference as tables:** commands, flags and the rules-file keys are tables with proper headers, so they're easy to scan. The key table explains only what the brief's example shows.
- **Visual style:** a plain single column, system fonts, and dark code blocks with high contrast. It follows the system light or dark setting and respects reduced-motion.
- **Code blocks:** they scroll sideways when they overflow, and the copy button has its own padding so it never covers text.
- **Copy button:** it is added by JavaScript, so the page has no dead button when scripting is off. It uses the clipboard API with a fallback for pages opened from `file://`. A live-region message announces "Copied" or a failure to screen readers.
- **Accessibility:** there's a skip link, visible focus rings, and each button has a specific label such as "Copy tern plan". Tables that scroll sideways are keyboard-focusable.

**Checks I ran**
- All six copy buttons put the exact expected text on the clipboard and switched to "Copied". The multi-line rules file kept its line breaks.
- There were no console or page errors.
- At 320, 375 and 768px the page had no horizontal overflow. At first the rules table overflowed at 320 and 375px, so I wrapped it in a scrolling container and re-ran the check.

**Not checked**
- I didn't run a screen reader, an automated accessibility audit, or Firefox or Safari.
- I haven't measured colour contrast; I chose the colours for high contrast but didn't verify the ratios.
- I didn't test the dark colour scheme.
- The "single downloaded binary" is mentioned without a link, because the brief gave no URL.