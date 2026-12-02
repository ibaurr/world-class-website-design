I built a single-page docs landing and getting-started page for Tern in `/work/site/`: `index.html`, `styles.css` and `main.js`. It uses plain HTML, CSS and JavaScript with no build step. The automated site check passed 31 of 31 items, and the copy buttons work in headless Chromium. Narrower screens still scroll the long quick-start lines sideways. I did not test with a screen reader, a real touch device, a real clipboard in other browsers, or on mobile Safari.

## What I built
- **Hero:** the one-line description, the install command with a copy button, and the four quick-start commands with their comments, also with a copy button.
- **Reference sections:** the rules file with an annotated example, a commands table, a flags table, a safety section, and the licence.
- **Navigation:** a sticky header nav, plus an "On this page" sidebar on wide screens that highlights the section you're in.
- **Content:** it uses only the facts in your brief. There are no statistics, users, versions, dates or repository URL. The binary download is mentioned with no link, because no URL was provided.

## Design decisions
- **Direction:** restrained, content-dense, and styled like a printed manual rather than a dark terminal. I rejected the obvious dark theme with JetBrains Mono and a neon accent.
- **Big idea:** the page works like a plan before an apply. You read it, copy the commands, and nothing happens until you choose to.
- **Type and colour:** Literata for text, Azeret Mono for code, on a warm paper ground with a deep olive accent. Fonts load from Google Fonts, not self-hosted, with system fallbacks. Code blocks stay dark so they stand out.
- **Layout:** the hero puts the install command and quick start in the first viewport. Below it, the sections use varied layouts: annotated definitions, tables, ruled columns and a plain band. There are no card grids.
- **Placeholders:** I explain `{date}`, `{name}` and `{year}` only as placeholders, because the brief doesn't say exactly what they resolve to.
- **Motion:** native CSS smooth scrolling only, switched off under `prefers-reduced-motion`. There is no scrolling library and no other animation.
- **Mobile:** on screens narrower than about 34rem the tables turn into stacked rows, so flag names like `--dry-run` no longer break mid-word.

## Reference research
I fetched two pages, but both returned text only with no CSS, so I could not inspect their visuals. I did not run the skill's teardown script.

| Reference | Observed | Adapted | Why |
|---|---|---|---|
| bun.sh/docs | Sidebar navigation, a "terminal" labelled code block, `#` comments inline | The "On this page" sidebar, and a labelled code bar | Readers find reference details quickly |
| ripgrep.dev | A short install section with a copy control, and `#` comments before each command | Install placed first in the hero, with the comments kept | Gets readers to try it within a minute |

## Checks I actually ran
- **`check_site.py`** passed 31 of 31 items. It covers overflow at 320, 768 and 1440px, semantics, contrast, keyboard focus, content without JavaScript, reduced motion, and links.
- **Playwright, Chromium:**
  - **Copy buttons:** I activated each of the three with the keyboard Enter key and read the clipboard back. The text was exact each time, and the console had no errors and no failed requests.
  - **Code-block scrolling:** the long lines fit at 1280 and 1440px. At 1024px and below the two longest blocks still scroll sideways. They take keyboard focus, so the clipped text is reachable. The 1024px result came from my own measurement, which reported the quick-start block as scrolling.
- **Screenshots:** I looked at the desktop and 320px renders and fixed the problems I saw.
- **Clipboard fallback:** I wrote one for non-secure contexts, but I did not test it separately.