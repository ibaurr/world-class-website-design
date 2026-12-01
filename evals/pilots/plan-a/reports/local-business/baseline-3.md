I built the site in `/work/site/`: `index.html`, `styles.css` and `script.js`. It is plain HTML, CSS and JavaScript, with no build step and no libraries. I could not open it in a browser here, so I have not seen it rendered and have not run the form.

## What's on the page
- **Hero:** your tagline, the address, a "Call 555 0142" button and a "Pre-order for pick-up" button.
- **Opening hours:** a table for all seven days, with Monday shown as closed. Today's row is highlighted using the visitor's device clock.
- **Menu highlights:** the six items with their prices. Only the sourdough has a description ("24-hour ferment"), because it is the only one you gave.
- **Pre-order form:** name, phone, pick-up date, items and an optional note. It says orders close at 18:00 the day before.
- **Find us:** address, a tap-to-call phone link and a tap-to-email link.

## Design decisions
- **Easy to read:** the base text is 20px in a serif, with 2rem headings. Contrast ratios are 6.8:1 or higher throughout, and every tap target is at least 3.25rem tall.
- **Phone first:** a fixed bar at the bottom of the screen has Call, Hours, Menu and Order buttons. The top navigation is hidden on small screens, so the bottom bar replaces it. On wider screens the bar disappears and the top navigation shows.
- **Voice:** warm and a little playful, for example "Slow dough, hot oven" and "let the bread do the talking."
- **Plain colours:** warm cream, dark brown and a rust accent.
- **Form errors:** each required field has its own message, shown under the field with the word "Problem:" so it doesn't rely on colour. A summary at the top names the fields that need fixing, and focus jumps to the first one. Fields are marked invalid for screen readers.
- **Date rules:** the picker blocks today and, after 18:00, tomorrow. It also rejects Mondays.
- **Success message:** it names the pick-up day. It also says plainly that nothing was sent and suggests calling to confirm.
- **Accessibility basics:**
  - a skip link;
  - one `<h1>` and a sensible heading order;
  - labels on every field;
  - visible focus outlines;
  - no motion for people who ask for reduced motion.
- **Left out on purpose:** no photos, reviews, awards, owner story, allergen claims or delivery. Prices have no currency symbol, because none was provided.

## Checks I ran
- `node --check` on `script.js` passed (syntax only).
- A script over `index.html` found no duplicate ids, no broken `#` anchors, no `aria-describedby` pointing at a missing id, and no label pointing at a missing field.
- I computed the colour contrast ratios for every text and background pair. They ranged from 6.8 to 15.7, above the 4.5 minimum.

## Not checked
- I did not view the layout at any screen size.
- I did not run the form validation or the success message.
- I did not test with a screen reader or the keyboard.
- I did not run an HTML validator or Lighthouse. Browsers and jsdom were not available here.

Please open it on a phone and try the form once before relying on it.

## Things to know
- The "today" highlight and the date cutoff use the visitor's device clock. You didn't give a time zone for Harbourtown, so a visitor in another zone could see slightly different cutoffs.
- I did not add an "open now" badge, for the same reason.