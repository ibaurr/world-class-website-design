I built the Salt & Ember Bakehouse site in `/work/site/`: `index.html`, `styles.css` and `app.js`. It is plain HTML, CSS and JavaScript with no build step and no external libraries.

**What's on the page**
- **Top of the page:** the tagline, a "Pre-order for pick-up" button and a tap-to-call button (555 0142).
- **At a glance:** address and a short hours summary sit directly under the opening buttons, so a phone visitor sees them without scrolling.
- **Hours:** a full hours table, with Monday shown as closed.
- **Menu:** the six items with their prices. Only the sourdough has a description ("24-hour ferment"), because the brief gives no others.
- **Pre-order form:** name, phone, pick-up date, items and an optional note. It sits above a "Find us" section with the address, phone and email links.

**Design decisions**
- **Readability:** the base text size is 18px, with a warm cream background and dark brown text. Buttons and inputs are at least 44–48px tall.
- **Navigation:** a sticky header links to Hours, Menu, Pre-order and Find us. There is a skip link at the top.
- **Prices:** shown as plain numbers (6.50), since the brief gives no currency.
- **Form errors:** each required field gets its own error message, written in plain words. A summary at the top links to each problem field. After a failed submit, focus moves to that summary.
- **Date rules:** Mondays are rejected. Dates past the 18:00-the-day-before cutoff are rejected, and the date picker's earliest date follows the same rule. The cutoff uses the visitor's device clock, because the brief gives no timezone.
- **Success:** the success message names the pick-up day and says it is a demo and nothing was sent. It points people to the phone number to be sure.
- **Not invented:** no photos, reviews, awards, allergen claims or delivery. The footer notes the business is fictional. There is also no "open now" indicator, since it would depend on the visitor's timezone.

**Checks I ran**
- `node --check` on `app.js` passed.
- In headless Chromium at 360px and 1200px wide, the page had no horizontal scroll and no JavaScript console errors.
- An empty submit showed four field errors and moved focus to the error summary.
- A Monday date, a past date and a bad phone number each showed the right message.
- A valid submission showed the success message and reset the form.
- I looked at the 360px full-page screenshot, and the layout reads cleanly.

**Not checked**
- I did not test with a screen reader.
- I did not run an automated accessibility audit or a measured contrast check.
- I did not test in Firefox or Safari.
- I did not look at the 1200px screenshot, only ran the same scripted checks at that width.