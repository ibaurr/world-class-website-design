I built the Hollow Oak Studio portfolio as a single-page static site in `/work/site/`: `index.html`, `styles.css` and `main.js`. It has no build step and no external dependencies. I didn't make project detail pages, because the brief marks them optional.

**Creative direction: "hollow oak"**
- **Hero:** the studio name becomes a tree-ring graphic. JavaScript draws about 17 wobbling rings from a fixed seed, so it looks the same on every visit. They crowd to one side like real growth, three are in ember, and the dark core is off-centre. The caption reads "Each ring is a year of growth. The middle is left empty on purpose." The rings fade in one after another.
- **Palette and type:** warm paper, ink, oak green and a single ember accent. The type is a system serif stack (Iowan Old Style, Palatino, Georgia), so there are no font downloads. The headline is large and plain, with only "quiet" in italic ember.
- **No photography:** each project gets its own inline-SVG graphic built from type, colour and layout, drawn from the facts you gave:
  - **Marrow:** a heavy hand-cut-style wordmark on warm paper, with a torn edge and a cut circle.
  - **The Long Table:** oversized type above a long table with a row of place settings.
  - **Field Notes from the Estuary:** two colours, a narrow text column, wide margins, and hand-drawn marginalia as scribbles only, with no invented words.
  - **Northlight Archive:** a timeline of blank frames that lift as the pointer moves over them. The 2023 and 2024 labels are on the timeline.
- **Layout:** the four projects alternate left and right, and the services sit on an oak-green band. The contact section is dark, with the email as the main element and "Open for projects from January."
- **Content rules:** I used only the provided facts, with no clients, testimonials, awards, team members or prices. The footer says the studio is fictional.

**Accessibility**
- Skip link, landmarks, one heading hierarchy, and a visible ember focus ring.
- Each graphic is an `img` with a descriptive label, and its inner SVG is hidden from screen readers.
- `prefers-reduced-motion` turns off the scroll reveals, ring fade-in, hover lift and smooth scrolling.
- The layout collapses to one column below 820px, and the logo's text label is hidden on narrow screens.

**Checks I ran**
- I loaded the page in headless Chromium at 1366px and 375px wide. There were no console or page errors, and no horizontal scroll at either width.
- I looked at full-page screenshots at both widths. They showed the Marrow wordmark clipped at the right edge, so I reduced its size, then re-checked it and it fits. I did not re-view the Long Table crop after nudging its text. I also replaced a services line that claimed "careful ones" with plainer wording.

**Checks I did not run**
- I did not run an automated accessibility audit (axe or Lighthouse).
- I did not measure colour contrast numerically. I picked the ember and the paper and ink pairings by eye, aiming for AA.
- I did not test with a screen reader.
- I did not test in Firefox or Safari.
- I did not test keyboard navigation beyond the focus-style setup.