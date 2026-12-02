I built the Salt & Ember Bakehouse site as a single page in `site/`: `index.html`, `styles.css` and `script.js`. It's plain HTML, CSS and JavaScript with no build step and no libraries. It works at 360px and 1280px wide, and the form shows errors and a success message as asked.

**What's on the page**
- **Top of the page:** the tagline "Slow dough, hot oven." and two large buttons, "Pre-order for pick-up" and "Call 555 0142". The call button dials the number on a phone.
- **Open status:** a status line shows open, closed, or opens at a given time, using the visitor's own device clock. The matching day in the hours table is highlighted.
- **Hours and address:** the hours table, the address, and tappable phone and email links.
- **Menu:** all six items with prices. Only the sourdough has a description, because it's the only one you gave one for. Prices have no currency symbol because none was specified.
- **Pre-order form:** name, phone, pick-up date, items and an optional note.
  - The date picker blocks dates that are too soon, and the page shows the earliest allowed pick-up date. That date follows the 18:00-the-day-before rule and skips Mondays, and typing a Monday or a too-early date gives an error.
  - Each required field has its own plain-language error message, shown beside the field and in a summary at the top that links to each field. Fields marked invalid are flagged for screen readers.
  - On success it shows a confirmation with the pick-up date written out, for example "Tuesday 8 December". The message says the form is a demo and sends nothing.

**Design decisions**
- **Readability for older customers:** 20px body text with a minimum of 17px. Contrast is strong: dark brown on cream, with white on dark brown in the header and footer. Fields and buttons are at least 52px tall, and errors use an icon and text as well as colour.
- **Phone first:** the navigation sits in a sticky bar and is just three links to the sections people look for. There's a skip link and a visible keyboard focus outline.
- **Voice:** warm and direct, with little playful touches in the copy.
- **Nothing invented:** no photos, reviews, awards, allergen claims, delivery or owner story.

**Checks I ran**
Using headless Chromium driven by Playwright, at 360px and 1280px wide:
- No horizontal scrolling and no console or page errors.
- An empty submit shows all four required-field errors and moves focus to the error summary.
- A bad phone number and a Monday date each give their own error.
- A valid submission shows the success message and moves focus to it.
- Every link, button and field is at least 44px tall. The first run found small phone, email and logo links, which I padded and re-ran.
- I looked at the 360px full-page screenshot. I didn't view the 1280px one.

**Not checked**
- I didn't run a screen reader, an automated accessibility audit (such as axe) or an HTML validator.
- I only tested in Chromium, not Safari or Firefox.
- I haven't measured the contrast ratios. The colours were chosen to be high-contrast but I didn't calculate them.
- The "open now" status uses the visitor's clock, not Harbourtown's. Anyone in another time zone could see the wrong status.
- When I ran it, the sandbox clock was outside opening hours, so I only saw the "Closed for today" status line, not the "Open now" or "Opens today at…" ones.