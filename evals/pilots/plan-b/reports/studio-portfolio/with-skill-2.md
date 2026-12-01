I built the Hollow Oak Studio portfolio as a single page, `index.html`, in `/work/site/`. The skill's `check_site.py` ends at 31 passed, 0 warnings, 0 failed, and I looked at screenshots of the hero and each project at 1440px and 390px.

**Files:** `index.html`, `styles.css` and `main.js`. There is no build step. The page loads Libre Caslon Display and Text from Google Fonts with no pinned version, and there are no other libraries.

## Creative direction
- **Ambition level:** expressive.
- **Big idea:** the studio's name is a tree cut open. The hero is a cross-section of tree rings with a hollow centre, and the work reads from the outer 2024 rings inward to 2023.
- **Signature moment:** the hero rings draw themselves in, with a crack running out from the hollow. Beside the work section, a sticky four-ring diagram lights up the ring for whichever project you are reading. It doubles as the project index.
- **Type and colour:** Libre Caslon Display and Text on a near-black ground, with a lichen-green accent.
- **Project plates:** each project gets its own paper and layout, built from type, colour and drawn graphics only. There is no fake photography.
  - **Marrow:** a rough-cut wordmark on warm paper stocks.
  - **The Long Table:** huge type, a row of place settings, and empty photo frames.
  - **Field Notes from the Estuary:** a two-ink book spread with wide margins and hand-drawn marginalia.
  - **Northlight Archive:** a working timeline slider with 12 placeholder frames.
- **Facts only:** each plate says plainly that its art is an illustration made for the page, not delivered work. No clients, awards, testimonials, team names or prices are invented.
- **Defaults I rejected:** my first instinct was Fraunces, cream paper and a peach accent. The skill dealt three alternatives. I rejected "Unbounded" (loud, wrong for the studio's voice) and "IM Fell English" (dark, magenta). I took the type from the "Libre Caslon" direction and made my own concept and layouts.
- **Motion:** smooth scrolling is native CSS, with no library. The hero rings turn slowly as you scroll, and plates fade in. With reduced motion on, all of this is switched off and the content stays visible.
- **Contact:** the email is a mailto link with a "Copy address" button that reports success or failure in text.
- **Extras:** a skip link, and a footer note that the studio is fictional.

## Reference comparison
| Reference | Observed | Adapted | Why |
|---|---|---|---|
| siteinspire.com | Fetched as text only. A top bar and category tiles, and project cards with a title, date and credit. | A plain index list with year beside each name, with no thumbnails. | Without photographs, a list of names and years is more honest than image cards. |
| minimal.gallery | Fetched as text only. Tag filters and a dark/light toggle. | Dark ground only. | The text didn't reveal the visual style, so this adaptation is weak. |

The fetches returned only text. No fonts, colours or interactions were verified, and I did not run `analyze_site.py`. Treat the research as thin; the concept comes from the brief.

## Checks I actually ran
- **`check_site.py`:** overflow at 320, 768 and 1440px, semantics, contrast, keyboard focus, content without JavaScript, reduced motion, and links. It first found sideways scroll at 320px and a low-contrast footer wordmark; I fixed both and it now passes.
- **Screenshots:** the hero and every project plate at 1440px and 390px. They led me to fix the Long Table headline overlapping its text, an invisible swatch, and stretched page mockups.
- **Console:** no errors in headless Chromium.

## Not tested
- Real screen readers, and real touch or trackpad scrolling.
- Browsers other than Chromium.
- Font loading offline. I did not confirm the Google font actually loaded; the page falls back to Georgia if it doesn't.
- Whether the slider reads well with a screen reader. It is a native range input with a live output.
- Whether the sticky project index on mobile is intuitive. It collapses to a small bar showing only the current project.

Not built: separate project detail pages (optional in the brief).