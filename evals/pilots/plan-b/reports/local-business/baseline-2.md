I built the site as a single page, `index.html`, with `styles.css` and `script.js` beside it in `/work/site/`. It's plain HTML, CSS and JavaScript with no build step and no CDN libraries. I never loaded it in a browser, so none of the visual or phone checks have been done.

## What's on the page
- **Header and top section:** a sticky header with anchor links to Hours, Menu, Pre-order and Find us. Under it is the tagline "Slow dough, hot oven." with two large buttons, "Pre-order for pick-up" and "Call 555 0142" (a tap-to-call link).
- **Hours and address:** two cards directly under the top section, so they appear without scrolling far on a phone. The hours table lists Monday closed, Tuesday to Friday, Saturday and Sunday. The address, phone and email are all tappable links.
- **Menu:** the six items with their prices. Only the sourdough loaf has a description, because it's the only one the brief gave.
- **Pre-order form:**
  - It has name, phone, pick-up date, items and an optional note.
  - Each required field shows its own error message next to it, and a summary at the top links to each problem.
  - The date field blocks Mondays and dates past the 18:00-the-day-before cutoff.
  - A valid submit shows a thank-you message with the chosen date.
- **Footer:** the same hours and contact details again, plus a line saying the business is fictional.

## Design decisions
- **Readable text:** the base text is 20px in a serif, with high-contrast dark brown on cream. Buttons and inputs are at least 44–56px tall, and links and nav items are large tap targets.
- **Mobile layout:** the layout is one column on a phone and two columns from about 736px wide. Hours and contact details come before the menu because that's what people look for first.
- **Warm, direct voice:** I kept the copy short and a little playful, like "Need to change something? Call us on 555 0142."
- **Accessibility:**
  - There is a skip link, one `h1`, labelled landmarks and a real table with row headers.
  - Every field has a visible label with "(required)" or "(optional)" shown in words.
  - Errors are not shown by colour alone: each starts with "Problem:", is linked to its field, and the first invalid field gets focus.
  - There is a visible focus outline and reduced-motion support.
- **Honesty about the form:** it sends nothing. The page says so, both under the form and in the success message, and points people to the phone number. This is a small departure from the brief's "simulate success". I did it so a visitor isn't misled into thinking an order was placed.
- **Left out on purpose:** no photos, reviews, awards, owner story, suppliers, allergen claims or delivery, and no map. There's no "open now" badge either, since the browser's clock could be in a different time zone from Harbourtown.
- **Cutoff uses the device clock:** the 18:00 cutoff is checked against the visitor's own clock for the same reason.

## Checks I ran
- `node --check` on `script.js`: syntax is valid.
- A script on the HTML: no duplicate ids, no broken `#anchor`, `for` or `aria-*` references, and no unclosed tags.
- The form logic in `script.js`, run in Node against a stand-in for the page's elements:
  - An empty submit gives four field-specific errors.
  - A bad phone number and a past date are each rejected with a clear message.
  - A Monday date is rejected as closed.
  - A valid submit gives the success state.

## Not checked
- Nothing was rendered, so the layout, colour contrast ratios and phone behaviour are untested, as is a screen reader.
- No Lighthouse or axe run, because no browser tooling was available here.
- Please open it on a real phone before relying on it.