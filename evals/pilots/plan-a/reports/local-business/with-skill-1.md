I built the Salt & Ember Bakehouse site as a single page in `/work/site/`: `index.html`, `styles.css` and `script.js`. It's plain HTML, CSS and JS with no build step. The only outside resource is Google Fonts (Young Serif and Atkinson Hyperlegible Next). The skill's automated check passes 31 of 31, and I tested the form in a real browser.

## Creative direction
- **Ambition:** restrained.
- **Big idea:** the page is a shop-front sign. The tagline is the hero, and the practical facts come before anything decorative.
- **Signature moment:** a live "Open now, until 16:00" or "Closed now. Opens today at 7:30" pill, plus today's row lit up in the hours table. Both come from the visitor's device clock.
- **Choices I rejected:** a serif-on-cream layout with a peach or terracotta accent was my obvious first pick, so I dropped it. I dealt three alternative directions with the skill's `diverge.py` and rejected them as a magenta technical look, a dark luxury look and a loud art-studio look. None fit a bakery for older customers.

## Design decisions
- **Type:**
  - Atkinson Hyperlegible Next is designed for low-vision readers and suits the owner's note about older customers.
  - Body text scales from 18 to 21px, with Young Serif for headings.
- **Colour:** cool "salt" white, ink, a deep ember red for accents, and one oven-dark band for the hours section.
- **Phone-first:**
  - The header stays visible with a one-tap "Call 555 0142" button and a four-link nav with no hamburger.
  - All buttons and inputs are at least 52px tall.
  - A strip under the hero repeats the hours, address, phone and email.
- **Layout:** hero, then facts strip, then dark hours band, then menu list with the sourdough "24-hour ferment" note and the prices, then pre-order form, then contact, then a large wordmark footer. No cards, and no two neighbouring sections use the same layout.
- **Form:**
  - It has four required fields (name, phone, date, items) and an optional note.
  - Each required field has its own error message, plus an error summary that takes focus and links to the fields.
  - The date check rejects Mondays and dates past the 18:00-the-day-before cut-off.
  - Success moves focus to a confirmation message that names the pick-up date and that day's hours.
- **Motion:** native smooth scrolling and a short headline fade-in, both switched off under `prefers-reduced-motion`. I didn't add a scrolling library.
- **Facts:** I invented nothing. The menu has no currency symbol because none was given, and only the sourdough has a description. There are no photos, reviews, awards or allergen claims, and I didn't add a map.

## Checks I actually ran
- **Automated check (`check_site.py`):** no sideways overflow at 320, 768 and 1440px, plus semantics, text contrast, keyboard focus visibility, content without JavaScript, reduced motion and links. It first warned that the email address broke mid-word at 320px. I shrank that text and it now passes clean.
- **Browser test (Playwright, Chromium, 390px phone and 1440px desktop):**
  - Submitting the empty form showed four error messages and moved focus to the summary.
  - A Monday date was rejected.
  - A valid Tuesday gave the success message with focus moved to it.
  - The open/closed pill rendered, and I saw no console errors.
- **Visual review:** I looked at the phone top-of-page and desktop full-page screenshots and they look right. I did not open the tablet or phone full-page screenshots, and I did not look at the form's error and success states in the images.

## Limitations
- **Not done:**
  - I did not inspect external design galleries, so there is **no reference-comparison table**; the skill asks for one. No external reference was verified.
  - I did not test with a screen reader, on real touch devices, or with wheel and trackpad scrolling. Keyboard focus was only checked by the automated script.
- **Form:** it is a simulation. Nothing is sent, and the success message says so ("Demo only… call 555 0142"). Remove that line when there is a real backend.
- **Open/closed pill:** it uses the visitor's own clock, not Harbourtown time. The 18:00 pre-order cut-off check works the same way.
- **Footer:** the line "A fictional business, made for a design exercise" is there only because of the brief.