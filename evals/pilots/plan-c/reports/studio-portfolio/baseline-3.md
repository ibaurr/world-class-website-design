The Marrow collision is fixed and mobile reflows cleanly: one column, no horizontal overflow, and the nav stays usable. I built the site as a single page, `site/index.html`, with `styles.css` and `main.js`.

## What I built
- **Sections:** hero, "What we do" (three services), four selected projects, and contact.
- **No images:** I had no project photos, so every visual is drawn in SVG, with CSS and JS for the effects.
- **Content:** only the provided facts are used. Nothing is invented: no clients, awards, testimonials, team, prices or street address. The fictional-studio disclaimer is in the footer.

## Creative direction
- **Concept:** the studio name becomes a tree trunk in cross-section. The hero is a field of hand-wobbled growth rings with a dark hollow cut into it, drawn in on load and slowly rotating as you scroll. The same ring motif recurs in the logo mark and in the Marrow graphic.
- **Palette and type:** bark-black, warm paper, and one rust accent. Fraunces serif at light weight carries the quiet tone; heavy weights are saved for project titles.
- **Voice:** short, plain copy that doesn't oversell.
- **Per-project artwork**, each tied to its brief:
  - **Marrow:** a rough hand-cut wordmark (SVG displacement filter) on grainy paper, over a ring cross-section.
  - **The Long Table:** Booking and Menu page layouts with huge type and one photo frame each, resting on a long table.
  - **Field Notes from the Estuary:** a two-colour book spread (navy and rust) with wide margins and drawn marginalia marks only, so no invented text.
  - **Northlight Archive:** a timeline browser with a working range-slider scrubber that moves a window and dims entries outside it.

## Checks I actually ran
- **Headless Chromium (Playwright)** at 1440px and 390px wide.
- **Console:** no console or page errors.
- **Overflow:** no horizontal overflow at either width.
- **Scrubber:** the slider updated its label correctly (set to 60%, it read "Window 60% along").
- **Screenshots:** I reviewed full-page desktop and mobile screenshots. The first desktop shot caught the reveal animation mid-fade, so I re-took it after the transition finished.
- **Marrow fix:** I fixed the wordmark overlap and viewed the mobile render, where it is clear. I did not re-view the desktop render of that change.

## Not checked
- I did not run a contrast tool, a screen reader, an axe audit, or a keyboard-only walkthrough.
- I did not test Firefox or Safari, or the page with a real network.
- Accessibility rests on design and code choices I did not test:
  - Landmarks, a skip link, and visible focus styles.
  - Titled SVGs and a labelled slider.
  - `prefers-reduced-motion` support.
  - Content stays visible if JS is off.
- The headline font loads from Google Fonts; offline it falls back to Georgia, so the look would change.
- I did not make project detail pages.