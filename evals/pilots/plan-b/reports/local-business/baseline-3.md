I built the site in `/work/site/`: `index.html`, `styles.css` and `app.js`. It is plain HTML, CSS and JavaScript with no build step and no libraries. It is a single page with a sticky nav: Hours, Find us, Menu, Pre-order.

**What's on the page**
- **Top of the page:** the name, the tagline, the address, the Tuesday to Friday hours, and two large buttons. One jumps to the pre-order form and one is a tap-to-call link to 555 0142.
- **Hours:** a table covering Monday (closed), Tuesday to Friday, Saturday and Sunday.
- **Find us:** the address, a tap-to-call button and a tap-to-email button.
- **Menu:** the six items with prices, grouped into "From the oven" and "To drink".
- **Pre-order form:** name, phone, pick-up date, items and an optional note.

**Design decisions**
- **Readability:** the base text is 20px with a serif body. The palette is warm cream, dark brown and a deep ember red. Buttons and inputs are at least 52px tall, and the nav links are at least 44px tall. Buttons go full-width on small phones.
- **Voice:** kept short and direct, using only the tagline and your facts.
- **Form errors:**
  - Each required field gets its own message in text, not just colour. The messages are tied to the fields for screen readers.
  - After a failed submit, an error summary with links to each field takes focus. It reads "Problem: …".
  - After a successful submit, the success message takes focus.
- **Date rules:** the date picker blocks past dates and Mondays. It also applies the 18:00 cut-off the day before, based on the visitor's own clock. After 18:00, the earliest pick-up date is the day after tomorrow.
- **Demo honesty:** the success message says no order was actually sent and tells people to call 555 0142 to confirm. I chose that so nobody thinks a real order was placed.
- **Accessibility basics:** skip link, visible focus outlines, `prefers-reduced-motion` respected, labelled form fields, and a proper table with headers.
- **Left out on purpose:**
  - No photos, reviews, awards, allergen claims, delivery or owner bio.
  - No currency symbol, because none was given, so prices read "6.50".
  - Only the sourdough has a description, since the brief gave none for the other items.
  - No "open now" badge. It would use the visitor's clock, which may not match Harbourtown's time.

**Checks I actually ran**
- **Syntax:** `node --check` passes on `app.js`.
- **Headless Chromium at 375px wide:**
  - There is no horizontal scroll, and no console or page errors.
  - Submitting an empty form shows 4 field errors and moves focus to the summary.
  - A Monday date is rejected with the "closed on Mondays" message.
  - A valid Friday date gives the success message with the date.
  - I did not separately confirm that a past date is rejected. The date I tried happened to be a Monday, so it hit the Monday message instead.

**Not checked**
- I took a screenshot but didn't look at it, so the look is unreviewed.
- I ran no screen reader or automated accessibility audit (such as axe).
- I measured no colour contrast. I chose dark-on-cream colours that should pass AA, but haven't measured them.
- I tested only one viewport and only Chromium, not Safari or Firefox.