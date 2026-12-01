I built the Hollow Oak Studio portfolio as one static page: `site/index.html`, `styles.css` and `script.js`. It has no build step and no CDN dependencies. I checked it in headless Chromium at 1366px and 390px wide.

**What's on the page**
- **Hero:** your position line, "We make quiet things that are hard to forget", set large beside a field of tree rings.
- **Selected work:** the four projects, in order, each with a graphic drawn in SVG from type, colour and layout.
- **Services:** the three services.
- **Studio:** a short paragraph using only the provided facts.
- **Contact:** hello@hollowoak.example and "Open for projects from January".

**Creative direction**
- **Concept:** the studio name became the motif. The rings are drawn with a hollow disc at the centre. They draw in on load and drift slightly as the pointer moves; with reduced motion set they sit still.
- **Palette and type:** dark bark brown and warm paper cream with an ochre accent, in a serif system-font stack. The headline is the main event.
- **Project graphics, one per project:**
  - Marrow is a rough, hand-cut wordmark on paper stock with a round label.
  - The Long Table is large type over a long table with place settings.
  - Field Notes is a two-colour book spread with a narrow text column, wide margins and handwritten marginalia.
  - Northlight is a timeline of abstract frames with a working slider that moves a marker along it.
- **Layout:** the four projects alternate sides, and the layout collapses to a single column on small screens.
- **Content rules:** there are no fake photos, clients, testimonials, awards or team names. Copy is limited to the provided facts. After a first pass I removed three things I had invented: "one room", "a few projects at a time", and the 2023/2024 axis labels on the Northlight timeline, which now read "Earlier" and "Later".

**Accessibility**
- A skip link, landmark regions, a sensible heading order and visible focus outlines.
- Each graphic has a text description, and the slider has a label.
- Motion respects `prefers-reduced-motion`.
- The mail link wraps rather than overflowing on narrow screens.

**Checks I ran**
- Loaded the page at both widths with no console or page errors.
- Confirmed there is no horizontal scroll at either width.
- Looked at full-page screenshots of both.
- Confirmed the timeline slider moves its marker.

**Checks I did not run**
- No automated accessibility audit such as axe or Lighthouse.
- No computed contrast ratios; the colour pairings are high-contrast by eye only.
- No keyboard-only walkthrough or screen-reader test.
- No testing in Firefox or Safari.
- I did not re-view the screenshots after the final copy edits, though the page reloaded cleanly.

I did not build project detail pages, since they were optional.