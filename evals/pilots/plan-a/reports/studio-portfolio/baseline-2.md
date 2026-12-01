The Hollow Oak portfolio is built in `site/`: `index.html`, `styles.css` and `main.js`. It is plain static files with no build step and no CDN dependencies. I checked it in a browser at desktop and phone widths, but only some of the accessibility checks.

**Creative direction**
The studio is called Hollow Oak, so the visual language is a tree cross-section. It is warm paper, moss green and rust, set in a serif with mono labels.
- **Hero:** the position line, "We make quiet things that are *hard to forget*", sits beside a large set of irregular growth rings with a hollow centre. The rings are generated in JavaScript and draw themselves on load.
- **Images:** there is no fake photography. Each project has a hand-built SVG plate that shows its design approach, captioned as an illustration rather than client artwork.
  - **Marrow:** a cream label on kraft paper with a unevenly rotated heavy wordmark and a hollow-ring stamp.
  - **The Long Table:** very large "Book a seat" type, an empty dashed frame marked "one photograph per page", and a long table with place settings.
  - **Field Notes from the Estuary:** a navy and rust two-colour book spread with wide margins, handwritten-style marginalia and tide lines.
  - **Northlight Archive:** a dark timeline with a working slider that moves a band of light along 12 ticks. It is labelled illustrative.
- **Layout:** the four projects alternate sides and keep the order and years from the brief.
- **Services:** the three services sit on a green band, each marked with one, two or three rings.
- **Contact:** a large email link, "open for projects from January", and "based in a coastal town".
- **Copy:** it stays understated and uses only the provided facts. The one-line descriptions under each project and service are my own wording built from the brief's details.
- **Fiction note:** the footer says the studio is fictional.

**Accessibility and responsiveness**
- **Structure:** there is a skip link, landmarks and a logical heading order.
- **Focus and SVGs:** focus styles are visible, and the informative SVGs have titles and descriptions. The decorative rings are hidden from assistive technology.
- **Slider:** the timeline slider has a label and a live-updating output.
- **Motion:** the ring animation and the slider transition switch off under `prefers-reduced-motion`.
- **Layout:** the project grids collapse to one column below 820px. The hero rings shrink on small screens.

**Checks I ran**
- **Browser load:** I loaded the page in headless Chromium at 1366px and 375px wide. There were no console or page errors, and no horizontal overflow at either width.
- **Slider:** I set the slider to 10 through script, and the output updated to "Position 10 of 12".
- **Visual check:** I looked at full-page screenshots of both widths.

**Checks I did not run**
- I did not run a screen reader or do a manual keyboard walkthrough.
- I did not measure contrast ratios. The colours were chosen to be high-contrast, but that is unmeasured.
- I did not render the ring-drawing animation, because screenshots used reduced-motion mode.
- I did not test other browsers.
- I did not build separate project detail pages. Each project lives as a section on `index.html`.