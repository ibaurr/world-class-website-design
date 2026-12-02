I built the landing page in `/work/site/` as three files: `index.html`, `styles.css` and `script.js`. I skipped the optional reference page, so all the reference material sits on `index.html`. It uses no build step and no CDN, and it has no invented numbers, users, versions or repository URL.

**What's on the page**
- **Hero:** a one-line description of Tern and the install command with a copy button.
- **Sections:** Install, Quick start, Rules file, Commands, Flags and Safety, then a footer with the MIT licence line and a note that Tern is a fictional tool.
- **Quick start:** the four commands as given, plus a short numbered explanation of each.
- **Commands and Flags:** each is a table.

**Design decisions**
- **Layout:** one narrow column, system fonts and a monospace stack. It has a sticky top nav, no decoration, and automatic light and dark themes. The main answer (install, then four commands) comes before the reference tables.
- **Code blocks:** they scroll sideways instead of wrapping, so commands and comments stay exact. Each can be reached by keyboard and has a descriptive label.
- **Copy button:** JavaScript adds it, so without JavaScript the page shows plain code with no dead buttons. It copies the text exactly as displayed, and it falls back to the older copy method when the Clipboard API isn't available. It announces the result to screen readers.
- **Narrow screens:** the copy button sits below each code block instead of over it, because on a 375px screenshot it covered the end of the install command.
- **Accessibility:** it has a skip link and a visible focus ring, and the tables use proper header cells. Wide tables scroll inside a focusable region, and smooth scrolling is turned off for users who prefer reduced motion.

**Checks I ran**
- I loaded the page in headless Chromium at 1280px and 375px wide. There were no console errors and no page-level horizontal scroll.
- Four copy buttons were added at each width. Clicking one gave the button the "Copied" label and put exactly `npm install --global tern-cli` on the clipboard.
- I looked at the 375px screenshot before the copy-button fix. I did not re-look at it afterwards. I also didn't view the 1280px screenshot or check the dark theme visually.

**Not checked:** I ran no automated accessibility audit, no screen reader, and no browsers other than Chromium. I haven't verified colour contrast numerically.

**Wording to review**
- Three lines go slightly beyond the facts you gave. `--verbose` is described as "Verbose output." and `--config <path>` as "Sets the path of the configuration (rules) file."
- The rules-file section describes `match` as a pattern selecting files, `rename` as the new file name and `move-to` as the destination directory. It names the placeholders only as used in your example and doesn't define what each one means.
- The binary is mentioned without a link, since none was provided.