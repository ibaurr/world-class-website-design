I built the Tern docs landing page in `/work/site/`: `index.html`, `styles.css` and `script.js`. It is plain files with no build step and no CDN.

**What's on the page**
- **Top of page:** a one-sentence summary and the install command (`npm install --global tern-cli`) with a Copy button, plus a note that a single downloaded binary is also available. The binary note has no link, because no URL was provided.
- **Quick start:** `init`, `plan`, `apply` and `undo` as four numbered steps, each with its own Copy button.
- **Reference:**
  - the rules file example, with a table of the three keys
  - a commands table with a "Changes files?" column
  - a flags table
  - the safety guarantees
  - the MIT licence
- **Navigation:** a sticky top nav, and a sticky "On this page" list on wide screens.

I kept the reference on the same page rather than adding a separate one. The page is short, and Ctrl+F finds anything.

**Design decisions**
- **Quick start copies one command per button.** The brief's quick-start block has trailing `# comments`, and zsh doesn't accept those by default in an interactive shell. Copying that block would break there. Separate buttons also avoid pasting `apply` and `undo` together.
- **Facts only.** The tables describe only what the brief says. For example, `{date}`, `{name}` and `{year}` appear as placeholders in the example, and I don't define what they expand to. There are no versions, stats, users, repository URL or Node requirement.
- **Styling.** It's a system font stack with a monospace face for code, one accent colour, and automatic light and dark themes. Colour is never the only signal.
- **Accessibility:**
  - a skip link and visible focus rings
  - code blocks you can reach with the keyboard and scroll sideways
  - table captions and row headers
  - a screen-reader announcement when a copy succeeds or fails
  - reduced-motion support
  - copy buttons are hidden unless JavaScript runs, so there are no dead buttons
- **Copy button.** It uses the clipboard API and falls back to the older copy method. If both fail, the button says "Press Ctrl+C".
- **Layout.** The code blocks sit beside the Copy button rather than under it. My first mobile screenshot showed the button covering the install command, so I fixed that.

**Checks I ran** (headless Chromium via Playwright, local file)
- **Page errors:** at 375, 768 and 1280 px wide there were no console or page errors.
- **Horizontal overflow:** at 375 px it measured 5px wider than the screen at first. I fixed it, and all three widths now fit.
- **Copy button, normal path:** I clicked two buttons and read the clipboard back. They held exactly `npm install --global tern-cli` and `tern undo`, and each button showed "Copied".
- **Copy button, fallback path:** with the clipboard API removed, the click still succeeded and showed "Copied".
- **Mobile layout:** I looked at a full-page 375 px screenshot, and at a top-of-page one after the button fix. I did not re-view the full mobile page or the desktop screenshot after the fix.

**Not checked**
- Safari and Firefox.
- A screen reader.
- A colour-contrast tool. I picked the colours to be high contrast but did not measure them.
- The dark theme, which I did not view.