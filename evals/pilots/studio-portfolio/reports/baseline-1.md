# Hollow Oak Studio portfolio: report

## What I built
A single-page static site in `site/` (`index.html`, `styles.css`, `main.js`; no build step). The only external dependency is Google Fonts (Fraunces, Instrument Sans, Caveat), with system-font fallbacks.
Sections: hero, four selected projects, services, studio, contact. All copy uses only the provided facts. The studio name, position line, services, the four projects with their years and descriptions, the email, "coastal town" and "open for projects from January" are all taken from the brief.

## Creative direction and key decisions
- Concept: a hollow oak is a tree cross-section. The hero is a generated, hand-wobbled set of tree rings with a hollow (ink) centre, two rust "accent" rings, and a crack. The rings draw in on load and drift with the pointer and scroll. The header logo is a ring that fills as the page scrolls. A closing ring motif returns in the contact section.
- Palette and type: warm paper, ink, oak-black and one rust accent. Fraunces (large, tight, italic "quiet") carries the quiet-but-confident voice, and Instrument Sans handles the body. Caveat is used only for handwritten marginalia.
- No fake photography. Each project gets a plate built from type, colour and graphics, matched to its brief:
  - Marrow: a hand-cut wordmark (SVG displacement filter) on a round label and a carton wrapper over kraft paper.
  - The Long Table: a browser mock with working, keyboard-accessible Booking/Menu tabs and a line drawing of a long table with place settings. Large type is the focus.
  - Field Notes: a two-colour (black plus vermilion) book spread with wide margins and handwritten marginalia.
  - Northlight Archive: a working timeline scrubber (range input) that moves a strip of abstract tonal blocks. A caption says they stand in for photographs.
- Small bits of UI and marginalia copy ("A seat at the long table.", "ebb", "slack water?", "Request a seat") are my own design copy and are not factual claims. The placeholders are labelled as such.
- Nothing invented: no clients, awards, testimonials, team names, prices or addresses.
- Accessibility: skip link, landmarks, one h1 and an ordered heading hierarchy, visible focus styles, and decorative SVGs hidden from assistive tech. The illustrations use role=img with descriptive labels. The tabs follow the ARIA tab pattern (arrow keys, Home/End). The slider has a label and aria-valuetext. `prefers-reduced-motion` is honoured (rings are static and reveals are off). The page works without JS, apart from the decorative rings and the Northlight frames.
- Responsive: the grids collapse at 860px, with a separate hero ring placement for mobile.

## Checks actually run (Playwright/Chromium)
- Loaded the page at 1440x900, 820x1100 and 390x844: 0 console errors or warnings, 0 horizontal overflow at all three.
- Clicked the Menu tab: the menu panel showed and the booking panel hid. Set the timeline slider to 6: the readout updated to "Frame 7 of 12".
- Viewed screenshots of the full desktop page and the desktop and mobile hero. I tweaked the hero ring masking, the mobile ring placement and the Northlight frame size after looking at them.

## Not run
- No automated accessibility audit (axe, Lighthouse), and no measured contrast ratios. I only estimated the key text and background pairs by hand.
- No screen reader test, and no keyboard walkthrough beyond the tab handler logic.
- No Firefox or WebKit testing. The range slider has Firefox styles, but they are untested.
- Not verified offline. Google Fonts was reachable in my test, but I did not confirm that the web fonts actually loaded. Fallback fonts would change the look slightly.
- I did not re-view the tablet, mobile full-page or Northlight plate screenshots after the last CSS tweaks. The Northlight frames could still look off at some widths.
- Project detail pages were not built (optional in the brief).
