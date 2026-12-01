I built the portfolio as a single static page: `site/index.html`, `styles.css` and `main.js`. It has no build step and loads nothing from a CDN.

## What I built
- **Hero:** your position line, "We make quiet things that are hard to forget.", next to a tree-ring graphic. The rings are drawn in JavaScript as slightly uneven paths, with a hollow in the middle. Every fifth ring is rust-coloured, and the whole graphic turns slowly as you scroll.
- **Selected work:** the four projects, each with the year, the kind of work and your description, plus a drawn plate. All four plates are SVG drawings built from type, colour and layout. The page says so and states that the plates are sketches, not photographs of the finished work.
  - **Marrow:** the word in uneven "hand-cut" letters on kraft-coloured paper.
  - **The Long Table:** a table seen from above, with a frame for one photograph.
  - **Field Notes from the Estuary:** a two-colour book spread with wide margins and scribbled marginalia.
  - **Northlight Archive:** a timeline with a highlighted window that slides along it.
- **Studio:** four people, and the three services as given.
- **Contact:** hello@hollowoak.example, open for projects from January, and based in a coastal town with no address.

I invented no clients, quotes, awards, team members or prices. The copy that isn't taken verbatim from the brief is short and plain-spoken, in the voice you described. Examples are "Four of us…", "We keep the work plain and let one good idea carry it", and "Start something quiet."

## Creative direction
The studio name suggests an oak with a hollow, so the visual idea is a tree's growth rings, which are quiet but hold a lot of time. The palette is warm paper (`#efe7d8`), near-black green ink, moss, and one rust accent. A dark ink band holds the studio section, with amber as a second accent there. The type is a system serif stack (Iowan Old Style, Palatino, Georgia), so there are no font downloads.

## Accessibility and responsiveness
- **Structure and keyboard:** the page has a skip link, landmarks, one h1 with h2 and h3 below it, and visible focus rings.
- **Plates:** each plate is an SVG with a title that describes it. Decorative graphics are hidden from screen readers.
- **Motion:** `prefers-reduced-motion` turns off the ring rotation, the timeline scan and the hover tilt.
- **Layout:** it collapses to one column below 820px. The email address is kept on one line so it never breaks mid-word.

## Checks I ran
- **Parsing and errors:** the HTML parsed with Python's parser, and Playwright/Chromium showed no console or page errors.
- **Overflow and wrapping:** there was no horizontal overflow at 1280, 390 or 320px, and the email stayed on one line at all three.
- **Visual review:** I looked at full-page screenshots at 1280 and 390px. They showed the email wrapping badly on desktop, which I fixed. I did not re-screenshot after the fix; I only re-measured overflow and line count.
- **Not run:**
  - an automated accessibility audit such as axe;
  - a measured colour-contrast check (the rust-on-paper pairing is only an estimate of about 5:1);
  - testing in Firefox or Safari;
  - a screen-reader pass.

I haven't tested any of these.