I built the Hollow Oak portfolio as a single-page static site in `/work/site/`: `index.html`, `styles.css` and `main.js`. There are no project detail pages and no build step. The only external dependency is Google Fonts.

## Creative direction
- **Ambition:** expressive.
- **Big idea:** the studio's name is a hollow trunk, so the site starts on dark bark and opens onto warm paper through an arched hollow.
- **Signature moment:** as you scroll, the hollow in the hero grows until it fills the screen. It swallows the headline and leaves you on the work index. It is not pinned, so scrolling stays free. With reduced motion the hollow stays static.
- **Type:** Besley (display) and Geologica (text). The headline is set large in Besley, with "hard to forget" in italic moss green.
- **Colour:** bark black, bone paper and moss green. The work plates each get their own ground.
- **Imagery:** there are no photographs. Each project is a graphic built from type and shape, and the footer says so.
  - **Marrow:** stacked warm paper sheets with a roughened wordmark.
  - **The Long Table:** a giant headline, a top-down table with seats, and two page sketches.
  - **Field Notes from the Estuary:** two-ink print, tide-line waves and marginalia drawn in, using strokes only with no invented words.
  - **Northlight Archive:** a working timeline slider with month and year readout. It is labelled an interface sketch with no photographs.
- **Layout:** the page alternates compositions: hero, index list, four distinct plates, studio facts, a large contact statement, and an oversized wordmark footer.
- **Copy:** it uses only the supplied facts. The "4 / 3 / 4 / Jan" figures are the people, disciplines, projects shown and opening month. There are no clients, testimonials, awards, team names or prices.
- **Scrolling:** native smooth scrolling, with no library added. Reveal animations are gated on JavaScript, so content shows without it.
- **Fonts:** if the Google Fonts request fails, the site falls back to Georgia and system-ui.

## Divergence step
My obvious answer was a cream page with Fraunces, a peach accent and an oak-leaf motif. I dealt three directions with `diverge.py` (seed 7) and took the dark palette, the green accent and the Besley/Geologica pairing from direction B. I rejected A (cool paper with rose) and C (monospace, magenta) as poor fits for a warm, hand-made studio.

## Checks I ran
- **`check_site.py`:** 31 passed, 0 warnings, 0 failed. It covers overflow at 320, 768 and 1440 px, semantics, text contrast, keyboard focus, content without JavaScript, reduced motion and links. Twelve elements could not be measured for contrast, so those are unverified rather than passed. An earlier run found a footer contrast failure and a word split at 320 px, and I fixed both.
- **Playwright screenshots:** I looked at desktop (1440) and mobile (390) at several scroll positions. They showed no console errors or failed requests, and led to fixes to the Marrow wordmark overflow, the stray hero arch edge and the studio spacing. I did not re-check the studio spacing fix or the mobile layout after the last edits.

## Not done or not verified
- **Reference table:** none, so "No external reference verified". I did not browse the design galleries or run `analyze_site.py`, so there is no reference-comparison table.
- **Manual testing:** I did not test with a real screen reader, a physical touch device or a trackpad.
- **Fonts:** I did not verify that Besley and Geologica actually loaded in the test browser, or their licences.
- **Reduced-motion look:** the automated reduced-motion check passed, but I did not inspect that state by eye.