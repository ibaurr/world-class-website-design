The site is built in `/work/site/`: `index.html`, `style.css`, `main.js`, and self-hosted fonts in `fonts/`. It's plain HTML, CSS and JS with no build step and no CDN dependencies.

## Creative direction
- **Ambition:** expressive.
- **Big idea:** "Hollow" is the oak's growth rings. Four projects become four rings, and the middle of the rings is left empty, which is the quiet.
- **Signature moment:** the hero's hand-drawn ring graphic draws itself in on load and turns slowly as you scroll. Each project row in the work list carries a four-ring icon with that project's ring lit in green.
- **Diverge step:** `diverge.py` with seed 41 assigned Direction C, and I used it unchanged.
  - **Type:** Prata for display, Wix Madefor Text for body.
  - **Colour:** cool paper (`#eef4fa`), ink, and one muted green (`#4b7859`).
  - **Sections:** statement hero, index list, long read, ruled columns, band, and a finale footer with an outlined wordmark.
- **No photography:** each project is a "plate" drawn for the page from the facts you gave. These are illustrations, not images of delivered work, and the page says so.
  - Marrow is a rough-edged "hand-cut" wordmark on warm paper with three stock swatches.
  - The Long Table is huge type with a dashed frame marked "one photograph".
  - Field Notes is a two-colour page with a wide margin and handwritten marks.
  - Northlight is a timeline scrubber.
- **Motion:**
  - Scrolling is native `scroll-behavior: smooth`, with no scroll library and no scroll hijacking.
  - Sections fade up as they scroll in; all animation is off under `prefers-reduced-motion`.
  - The project list is a native `<details name>` accordion, so it works without JS.
  - The service "See …" links open the matching project.
  - There is a copy-email button with a live status message.

## Content
- I used only your facts. There are no invented clients, awards, testimonials, team members or prices.
- The "Studio" copy is my own paraphrase of the brief's facts and the position line.
- The copyright line states it's a fictional studio.
- I did not build project detail pages, since they were optional.

## Reference comparison

| Reference (URL) | Observed | Adapted | Why |
|---|---|---|---|
| https://www.pentagram.com (measured) | Font "Plain" at 400 weight; colours `#fff`, `#222`, `#e61428`; the index screenshot shows a heading above a short intro and project tiles with captions. | A plain title-and-caption index with no cards. | Lets the work read as a list, not a gallery. |
| https://www.locomotive.ca (measured) | Fonts LocomotiveNew and Helvetica Now Display; colours `#000` and `#fff` only; a full-bleed hero with a big type lockup. | The hero is led by large display type. | Type has to carry the identity, since there's no photography here. |

Only these two sites were measured with `analyze_site.py`, and I looked at one screenshot from each. I did not inspect the galleries or any other sites. What I took from both was general rather than specific.

## Checks run
- **Site checker:** `check_site.py` ended at 33 passed, 0 warnings, 0 failed. It covers overflow at 320, 768 and 1440 pixels, semantics, contrast, keyboard focus, content without JS, reduced motion, links and page structure. It first caught horizontal overflow at 320px, which I fixed and re-ran.
- **Console and network:** a Playwright run over HTTP showed no console errors and no failed requests.
- **Screenshots:** I looked at desktop and mobile renders of the hero, the open project panels and the footer.
- **Fixed after screenshots:** the Marrow wordmark touched the edge of its plate, the giant footer wordmark was wider than the page column, and the footer fine print never faded in because of the scroll-reveal margin.

## Not done
- No testing on real touch devices or trackpads.
- No screen-reader run; accessibility rests on the automated checks plus semantic markup.
- No cross-browser testing beyond Chromium.
- Opening `index.html` directly as a file makes the font preload log a CORS error. It's fine over HTTP.
- The `site/` folder is not in a git repository, so I made no commits.