I built the Hollow Oak Studio portfolio as one page: `/work/site/index.html`, with `styles.css` and `main.js`. It has no build step, no libraries and no external requests.

**Creative direction: growth rings.** "Hollow" and "oak" suggested a tree cross-section.
- **Hero:** the position line is set very large. Beside it is a procedurally drawn tree-ring cross-section with a hollow centre and a few cracks. Two rings are labelled 2023 and 2024, which are the only years in the four projects. The rings draw themselves in on load.
- **Work:** the four projects are listed newest ring first, with alternating layouts. Each has an illustration built from type, colour and layout, and no fake photography:
  - **Marrow:** a rough, hand-cut wordmark on warm paper stock.
  - **The Long Table:** huge "Booking" and "Menu" type above a long table seen from above, with plates.
  - **Field Notes from the Estuary:** a narrow two-colour text column in wide margins, with handwritten marks beside it.
  - **Northlight Archive:** a timeline with a marker you can move with a slider.
- **Other sections:** services, a dark band, and a large contact email. The page says "open for projects from January" and "a coastal town".
- **Palette and type:** paper, ink and oak brown, with one rust accent. The font is a system serif stack, so nothing needs to load.

**Content:** the copy comes from your provided facts. The only wording I added is small:
- the section headings "Selected work", "What we do" and "Have something quiet in mind?";
- a line saying we keep the work small enough to do carefully;
- the footer note that the studio is fictional.

I added no clients, awards, testimonials, team members or prices.

**Accessibility:**
- There is a skip link and a clear focus ring.
- The page uses landmarks and a proper heading order.
- Each illustration has a text description.
- The motion stops under `prefers-reduced-motion`.
- The text colours were chosen to stay readable on the paper background. I did not measure the contrast ratios.

**Checks I ran:**
- Headless Chromium (Playwright) loaded the page at 1366px and 390px. There were no console or page errors, and no horizontal scroll at either width.
- I looked at full-page screenshots at both sizes. That showed three problems, which I fixed:
  - the ring year labels collided with the ring lines;
  - the services note was misaligned;
  - the flipped project rows (The Long Table and Northlight Archive) had an undersized panel.
- After the fixes I re-ran the load and error check at both widths and reviewed the mobile screenshot again. The mobile layout looked right, but at that screenshot size I couldn't confirm the ring-label fix. I did not re-view the desktop screenshot, so the desktop flip-row and services-note fixes are unconfirmed.

**Not checked:**
- keyboard navigation, beyond the focus styles being present
- a screen reader
- an automated accessibility audit
- Firefox and Safari
- the pages as served from a web server, since I only opened them from disk

There are no separate project detail pages. Each project is a section on the main page.