I built the site as three files in `/work/site/`: `index.html`, `styles.css` and `script.js`. It's a single page with no build step and no external libraries.

## What's on the page
- **Top of the page:** a sticky nav (Hours, Menu, Pre-order, Find us) and a hero with the name, tagline and address. Three large buttons sit under the hero: **Call 555 0142** (a `tel:` link), **Pre-order** and **Opening hours**.
- **Opening hours:** a table with today's row highlighted and a line such as "Today (Tuesday): open 7:30 to 16:00". On Mondays the line says you're closed and reopen Tuesday at 7:30.
- **Menu:** the six items and prices, grouped as "From the oven" and "To drink". Only the sourdough has a description, because that's the only one you gave me.
- **Pre-order form:** name, phone, pick-up date, items and an optional note. Each required field has its own error message. A successful submit shows a success message that names the customer and the date. Nothing is sent anywhere, because the success is simulated in the browser.
- **Find us:** address, phone and email as tappable links.

## Design decisions
- **Readability for older phone users:**
  - Body text is 20px, with 18–19px labels and form inputs.
  - Tap targets are at least 52px high.
  - Text is dark on cream, with the main brand colour as a deep rust.
  - Buttons stack full-width on narrow screens.
  - Calling and pre-ordering are one tap from the top.
- **Voice:** warm and direct, with plain wording ("Slow dough, hot oven" is the only flourish).
- **No invented content:** there are no photos, reviews, awards, allergen claims or delivery. Prices show no currency symbol, since none was given.
- **Date rules on the form:**
  - The earliest pick-up date is tomorrow, or the day after if it's already past 18:00 on the visitor's device. This is how I applied your "18:00 the day before" rule.
  - Mondays are rejected.
  - The earliest available date is shown next to the field.
- **Accessibility:**
  - Errors are linked to their fields and shown in text with a warning icon, not by colour alone.
  - The first invalid field gets focus on submit.
  - The success message is announced to screen readers.
  - There is a skip link and a visible focus ring.
  - Smooth scrolling is turned off for reduced-motion users.
- **Today's row:** it uses the visitor's device clock, not Harbourtown time, which is fine for a local business.

## Checks I ran
These ran in headless Chromium with Playwright:
- **Layout:** no horizontal overflow at 360px, 768px and 1280px, and no console or page errors.
- **Mobile screenshot:** I checked the 360px full-page screenshot by eye, and the layout looks right.
- **Empty submit:** all four required-field errors appear, focus moves to Name, and no success message shows.
- **Bad input:** "abc" as a phone number and a Monday date each give their specific error.
- **Past date:** a past date gives the "pre-orders close at 18:00 the day before" error.
- **Valid submit:** a valid entry shows the success message and clears the errors.
- **Tap targets:** every control is at least 44px high except four inline text links (the brand name, the phone and email links, and "See full hours").

## Checks I did not run
- I did not run an automated accessibility audit such as axe or Lighthouse.
- I did not measure colour contrast numerically.
- I did not test with a real screen reader.
- I did not test in Firefox or Safari, or on a physical phone.
- The native date picker looks different from browser to browser.