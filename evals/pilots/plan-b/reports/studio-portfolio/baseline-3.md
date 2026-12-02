I built the Hollow Oak Studio portfolio as a static site in `/work/site/`: `index.html`, `style.css` and `script.js`. There are no libraries, no build step and no external requests. I checked the layout and console in a browser at desktop and mobile widths. I did not test accessibility or the scroll animations.

## Creative direction
The studio is named for a hollow oak, so the site is a cross-section of the trunk. The hero is a ring diagram with a dark hollow at its centre, and the position line sits beside it.

- **Rings as navigation:** Each of the four projects is one ring, with the 2024 projects on the outer rings and the 2023 ones inside. The numbered markers link to the project sections. A text legend repeats the same links for keyboard and screen-reader users.
- **No photography:** Each project has its own illustration drawn in SVG, based only on the facts in the brief:
  - **Marrow:** a rough-edged, hand-cut wordmark on a warm paper label.
  - **The Long Table:** huge "Book" and "Menu" type over a long table with place settings.
  - **Field Notes from the Estuary:** a two-colour book spread (blue ink and rust) with wide margins, scribbled marginalia and a tide line.
  - **Northlight Archive:** a timeline with outlined frames and one highlighted.
- **Palette and type:** Warm paper, ink black and rust, with moss and estuary blue used only inside the project illustrations. The type is a system serif for headings, and the layout uses hard offset shadows.
- **Voice:** The copy is plain and short, and uses only the provided facts. There are no clients, awards, testimonials, team members or prices.
- **Services and contact:** The services are marked with 1, 2 and 3 rings. The contact section is dark with a faint ring motif and the email address.

## Accessibility and responsiveness
- The page has a skip link, landmarks and a logical heading order.
- Every illustration has a text description.
- Focus outlines are visible and the legend links are at least 44px tall.
- Colour pairs were picked for contrast, but I did not measure them.
- Motion respects `prefers-reduced-motion`, and the page still works without JavaScript.
- The layout stacks into one column below 860px.

## Checks I ran
- Playwright/Chromium full-page screenshots at 1440px and 390px wide, which I looked at.
- No horizontal overflow and no console errors at either width.
- That review caught the Marrow wordmark spilling past its label. I shrank it and re-rendered. I looked at the 390px render after the fix, but not the 1440px one.

## Not checked
- The screenshots used reduced motion, so I never saw the ring draw-in or the scroll-reveal animations.
- I did not run an HTML validator, a contrast checker or a keyboard-only or screen-reader pass.
- I did not test other browsers.
- I did not build project detail pages, since they were optional.

The footer reads "© 2026", based on today's date. The year isn't in the brief, so change it if you prefer.

The generator `tools/rings.py` and the template `tools/index.tpl` are outside `site/`. Edit those and re-run the script if you want to change the rings, since `index.html` is generated from them.