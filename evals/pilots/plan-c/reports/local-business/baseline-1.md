I built the site in `/work/site/`: `index.html`, `styles.css` and `script.js`. It is plain HTML, CSS and JS with no build step and no libraries.

**What's on the page**
- **Top of the page:** the tagline, a "Pre-order for pick-up" button and a tap-to-call button for 555 0142. Directly below are the address and a compact hours summary.
- **Opening hours:** a full table, closed Monday included. It highlights today's row using the visitor's device date. I left out an "open now" badge because I have no timezone for the fictional town, so it could be wrong.
- **Menu:** all six items with prices. Only the sourdough has a description (24-hour ferment), because the brief gives none for the others. Prices have no currency symbol, because none was provided.
- **Pre-order form:** name, phone, pick-up date, items and an optional note.
- **Contact:** address, tap-to-call phone and tap-to-email links. There is no map, because I had nothing real to put on it.

**Design decisions**
- **Readability for older customers:** body text is 20px serif, headings and buttons are sans-serif, and the contrast is dark brown on cream. Tap targets are at least 44–52px tall. There is a visible focus ring, a skip link, reduced-motion support and a labelled hours table.
- **Phone-first:** the address and hours sit above the fold, and the header navigation stays visible as you scroll.
- **Form errors:**
  - Each required field has its own message, shown under the field with a ⚠ icon and a red border, so it isn't colour alone.
  - A summary at the top links to each problem field and takes focus on a failed submit.
  - Errors clear as the visitor corrects the field.
- **Date rules:** Mondays are rejected. Dates inside the 18:00-the-day-before cutoff are rejected too. The cutoff uses the visitor's device clock.
- **Success message:** it says the submission is simulated, uses the visitor's name and asks them to call to confirm. I chose honesty over implying an order was really placed.
- **Nothing invented:** there are no photos, reviews, awards, allergen claims, delivery or owner story. The page says it is a fictional business.

**Checks I ran**
- I ran a Playwright Chromium script at 375px width. It confirmed there is no horizontal scroll and no console or page errors.
- Submitting an empty form showed 4 per-field errors, and focus moved to the summary.
- A bad phone number plus a Monday date gave the two correct errors.
- A valid Tuesday order showed the success message and cleared the form.
- I looked at a mobile full-page screenshot. The header appears mid-page in it, but that is just how the sticky header shows up in a full-page capture.

**Not checked**
- I ran no desktop layout review (I took a 1280px screenshot but didn't look at it), no Firefox or Safari testing and no real screen-reader test.
- I ran no automated contrast or accessibility audit (such as axe or Lighthouse). The contrast claim comes from the colours I picked, not a measurement.
- I didn't test the 18:00 cutoff boundary at different times of day.