I built the Hollow Oak Studio portfolio as a single static page, `site/index.html`, with `style.css` and `main.js` beside it. It uses no build step and no external libraries or fonts.

**Creative direction**
- **Concept:** "Hollow" as a tree-ring cross-section. The hero has slowly rotating, hand-wobbled growth rings that are generated in JS. The centre is left empty with a thin rust outline, so the quiet part of the tagline is literal.
- **Palette and type:** warm paper, ink, oak green and one rust accent. I used system serif stacks with heavy weights next to light italics, so the type does the work that photography would. The only copy I added is the short line under "Services" and the contact sentence "Write to us and tell us what you're making."
- **Projects:** with no photographs available, each of the four projects has a drawn SVG built from its own brief:
  - **Marrow:** a hand-cut wordmark on paper stocks.
  - **The Long Table:** huge type over a long table with place settings.
  - **Field Notes:** two-colour print with wide margins, scribbled marginalia and a tide line.
  - **Northlight:** a timeline you can scrub with a labelled slider. It is hidden when JS is off.
- **Layout:** project rows alternate sides and collapse to a single column under 760px.
- **Copy:** it sticks to the provided facts, with no invented clients, awards, testimonials, team names or prices. The footer says the studio is fictional, as the brief notes. Contact is the email address, a coastal town and "open for projects from January", with no year.

**Accessibility**
- There is a skip link and proper landmarks and headings.
- Focus rings are visible.
- Decorative SVGs are hidden from screen readers, and the text carries the content.
- Motion respects `prefers-reduced-motion`.

**Checks I ran**
- I loaded the page in headless Chromium at 1440px and 375px wide. There were no console or page errors, and no horizontal overflow at either width.
- I looked at full-page screenshots at both sizes, and the layout and the scrub slider rendered correctly.
- I removed one line I had made up, which claimed the studio takes on a few things at a time. I did not re-render after that text-only edit.

**Not done:** no automated accessibility audit (axe or Lighthouse), no colour-contrast measurement, no keyboard walkthrough, and no testing in Firefox or Safari. I judged colour contrast by eye only, so the small rust text on paper is the one most worth measuring. I did not build project detail pages.