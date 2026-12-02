I built the Hollow Oak Studio portfolio as a single static page in `/work/site/` (`index.html`, `styles.css`, `main.js`). There are no project detail pages. The skill's site checker ended at 33 passed, 0 warnings, 0 failed.

## Creative direction
- **Ambition:** expressive.
- **Big idea:** the studio is "hollow" like an oak. The work sits inside a tree-ring hollow, one project at a time.
- **Signature moment:** in the hero, the four projects are listed as an index. Hovering or focusing a row swaps the specimen drawing inside a ring-shaped window. The rings draw in on load. It also works by keyboard focus and tap.
- **Direction dealing:** I ran `scripts/diverge.py` with tones calm,craft and seed 1319637549, and built the assigned Direction A without overriding it.
- **The obvious answer I avoided:** Fraunces, a cream ground with a peach accent, and a hero/work/studio/contact sequence.
- **Type:** Azeret Mono for headings and Literata for body text, loaded from Google Fonts with `display=swap`.
- **Colour:** dark warm ground (`#130f07`), warm off-white text, one muted rose accent.
- **Layout, in section order:** index hero, specimen grid, sticky-split studio section, ruled spec table of services, a large pull-statement contact line, quiet footer.
- **Imagery:** there is no photography. Each project has a drawing made for this page from its description: a hand-cut wordmark on paper (Marrow), "Book a seat" over a long table (The Long Table), a two-colour page with red marginalia (Field Notes), and a timeline with framed slots (Northlight). A note on the page says so.
- **Copy:** only the provided facts, with no clients, awards, testimonials, team or prices. The studio section says there is no team page, client list or price sheet to show. The footer says it is a fictional studio and the email is a placeholder. A few lines are interpretation rather than fact, for example "each leans on one decision" and "what we hope people remember".

## Motion
- Native `scroll-behavior: smooth`, only when reduced motion isn't requested. I didn't add a scrolling library.
- Fade-up reveals on scroll, set up so the content stays visible with JavaScript off.
- The ring draw-in and the specimen cross-fade are the only other animations.
- `prefers-reduced-motion` turns all of it off.
- Nothing hijacks scroll. The only sticky element is the studio heading on wide screens.

## Reference table

| Reference | Observed | Adapted | Why |
|---|---|---|---|
| pentagram.com (measured) | Plain at 52px/400 with tight tracking, one weight; near-black and white with a red accent; the work sits at the top of the page | The work leads the page, text is restrained, and there is one accent | Fits a studio that makes "quiet" things |
| order.design (measured) | Pitch Sans at 12px; `#141414` ground with `#787878` secondary text; a lowercase text index; packaging shown in a grid | A dark ground, a small-type index, and project graphics as the visuals | Shows how a project can stand in for a hero on a dark page |

I measured both with `analyze_site.py` and looked at their screenshots. I did not inspect gallery sites such as Awwwards.

## Checks I actually ran
- The skill's `check_site.py`, which covers:
  - overflow at 320, 768 and 1440px
  - semantics, contrast, keyboard focus and links
  - content with JavaScript off
  - reduced motion
  - page structure
- My own Playwright screenshots at 1440 and 390px, with no console errors or failed requests.
- Issues found and fixed along the way:
  - A class-name clash that broke the services section and caused horizontal overflow.
  - The Marrow wordmark clipped in the ring window.
  - A small touch target on the email link.
  - Mobile hero order. I changed it so the headline shows first.

## Not tested
- Real touch devices and trackpad scrolling.
- Screen readers (checked only by semantic structure).
- Safari and Firefox (Chromium only).
- Clipboard copy in a real browser. The button has a fallback message for when copying fails.
- Google Fonts needs network access. If it's unavailable, the page uses the fallback fonts, which I didn't review visually.