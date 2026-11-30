# Hollow Oak Studio: build report

Note: the brief asked for this report at `report.md`, but the Write tool refused the file ("Subagents should return findings as text"). I did not work around the refusal, so `<run folder>/report.md` does not exist. This message is the report.

## What was built
A single-page static site in `<run folder>/site\`: `index.html`, `styles.css`, `main.js`. There is no build step. `tools/gen.py` and `tools/template.html` produce `index.html` (they inline the growth-ring SVG paths), but the output is plain static files. Fonts load from Google Fonts (Fraunces, Instrument Sans, Caveat). There are no other libraries. I made no project detail pages, which the brief lists as optional.

Sections:
- sticky header with a wordmark whose ring fills as you scroll, plus Work / Studio / Contact and "Open for projects from January"
- hero
- Selected work (four projects)
- Studio (the position, the four-person fact, three services linked to the projects)
- Contact (email, copy button, open from January, based in a coastal town)
- footer

I used only the brief's facts. There are no invented clients, awards, testimonials, team names, prices or photographs.

Each project plate is an original SVG drawing, and the page says so ("no photographs here... not client artwork"). Four small bits of invented decorative text sit inside the drawings: "Tide", "ebb", "flood?" in the Field Notes plate. The Marrow label text ("BONE BROTH · SMALL BATCH") and "Booking"/"Menu" in the Long Table plate come from the brief.

## Creative direction
- **Ambition level:** expressive. A design-studio portfolio invites a distinct concept, and I kept the motion to a small system.
- **Big idea:** the site feels like the cross-section of an oak with a hollow at its centre, because the studio makes quiet things. The ring motif shows up in the layout (hero), motion (rings draw in), colour (paper, ink, one ember accent), graphics and copy tone. The graphics include the header glyph, the Field Notes diagram, the Long Table plates and the dark contact section. The copy is short and plain.
- **Signature moment (the hero):**
  - Trigger: page load, then scroll.
  - Change: about 27 irregular growth rings draw in around an empty hollow while the headline words slide up out of masks. On scroll the rings drift outward at slightly different rates.
  - Timing: 1.2s ease-out per ring with a 55ms stagger, and a 70ms stagger on the words.
  - Reduced motion: rings static, words in place, no drift.
  - Mobile: the same drawing, cropped.
- **Typography:** Fraunces (light, tight tracking, italic ember emphasis on "hard to forget") over Instrument Sans, with a fluid `clamp()` type scale as tokens.
- **Colour:** paper `#eee7d8`, ink `#1c1915`, ember `#a63f18`, and one dark section.
- **Imagery:** four drawn plates share one grain overlay and one clip-wipe reveal.
  - Marrow: a hand-cut wordmark (SVG displacement filter) on a cream label over kraft paper.
  - The Long Table: a top-down long table with 13 place settings and one empty seat.
  - Field Notes: a two-colour spread with narrow columns, wide margins, handwritten marginalia and an annotated ring diagram.
  - Northlight Archive: a dark timeline sketch with empty frames and a real keyboard-operable range slider. The slider moves a marker and lights the nearest frame, and it is labelled a sketch, not the archive.
- **Layout variation:** each project has a different composition.
- **Motion and scrolling:**
  - Smooth scrolling is native `scroll-behavior: smooth`, only under `prefers-reduced-motion: no-preference`. I used no Lenis and no scroll hijacking.
  - `scroll-padding-top` keeps anchors clear of the sticky header.
  - The motion tokens are one ease-out, one ease-in-out and three durations.
  - Content is visible by default and is hidden only after JS sets the `js` class.
- **Interface states:** the copy-address button shows a success message and honest failure messages in a polite live region. The copy button and slider appear only when JS works, so the mailto link stays the primary path. Links, button and slider have hover, active and focus states. There is no 404 or loading state, because it is a single static page.

## Reference comparison (inspected with `scripts/analyze_site.py`; output in `teardown/`)
| Reference | Observed | Adapted | Why |
| --- | --- | --- | --- |
| https://www.pentagram.com | One grotesque at 52/32/16px, regular weight, -0.02em tracking at display size. White, black and #222 surfaces with one red accent (#e61428). Ease `cubic-bezier(0.4,0,0.2,1)` at 0.3–0.4s, GSAP detected, full-bleed photo hero. | The same restraint (one accent, regular weights, tight display tracking), but with a serif display, no photography and a drawn hero. | An established studio lets type and one accent carry the identity. Hollow Oak has no photography, so graphics replace it. |
| https://www.siteinspire.com | 24px/1.33 headings, 14–16px body, about -0.02 to -0.03em tracking, 3-column grid with 48px gaps, 0.1–0.15s hover transitions, no animation library. | Tight negative tracking everywhere, quick 180ms hover and focus transitions, generous uniform gaps. | Fast, quiet feedback suits "understated". |
| https://minimal.gallery | Inter 36px/1.12 at weight 510, -0.032em tracking, 17px body, dark surfaces, 0.2s ease, text max widths of 420–559px. | Narrow text measures (62ch max) and a dark inverse contact section. | Short measures keep the copy plain-spoken, and a dark close changes the scene. |

Evidence: these come from the teardown numbers. I opened one screenshot each for Pentagram (top of page) and Siteinspire (second screen). The minimal.gallery row comes from its report only; I did not open its screenshots. I inspected no interactions beyond a single page load.

## Checks actually run
- **`evals/check_site.py`:** the final run was 28 passed, 0 warnings, 0 failed. It covers overflow at 320/768/1440, semantics, contrast, focus visibility, JS-off content, reduced motion, internal links, console and network errors, and page weight.
  - The first run failed on horizontal overflow at 320px because the header was too wide. I fixed it with a narrow-phone header rule and re-ran.
  - An intermediate run warned that only 88% of the text was visible with JS off. I had hidden one note without JS, so I reverted that and re-ran clean.
  - The checker could not measure contrast over the ring SVG backgrounds. Text sits inside the hollow, away from the lines, and the hero footer text has a paper-coloured text-shadow.
- **Screenshots:** I captured 1440x900, 768x1024 and 390x844 at every scroll depth (`qa/shots/`) and looked at the desktop and mobile ones. I captured the tablet shots but did not open them. I saw no console errors or warnings during those loads.
- **Playwright manual checks (`tools/manual.py`, `tools/focus.py`):**
  - Reduced motion: ring animation was none, words were untransformed, scroll-behavior was auto, and plates were visible.
  - JavaScript off: the full page renders and the plates are visible.
  - Tab order: all focusable elements follow DOM order.
  - Slider: arrow keys work and update `aria-valuetext`.
  - Focus position: the focused slider and button land inside the viewport, below the sticky header.
  - Anchors: nav anchors land 80px below the viewport top.
  - Copy button: success was confirmed by reading the clipboard back, and the failure message appears when the clipboard is removed.
- **Fixes found by screenshots:**
  - Plates stayed invisible because IntersectionObserver never fires on a fully clipped element. The parent article is now observed.
  - The italic "d" ascender in the headline was clipping in the word mask, so I added padding.

## Not run, and limits
- No screen-reader testing (NVDA or VoiceOver), no axe, no Lighthouse and no performance profiling.
- No 200% zoom test. I tested 320px reflow only, via the checker.
- No real touch device, Safari or Firefox. The Marrow filter, `color-mix` and `text-wrap: balance` are untested outside Chromium.
- I did not test mouse-wheel or trackpad feel beyond native smooth scroll. I used no pinned or horizontal-scroll recipes, so nothing can trap scrolling.
- Fonts come from Google Fonts at runtime: not self-hosted, no preload and no metric-matched fallback. A font-swap shift is possible on slow connections.
- There is no social preview image, no project detail pages and no 404 page.
- The studio is fictional, and the `.example` email is the one given in the brief.
