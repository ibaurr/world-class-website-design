I built the Salt & Ember Bakehouse site as a single page in `/work/site/`: `index.html`, `styles.css` and `script.js`. It's plain HTML, CSS and JavaScript, with no build step and no libraries.

**What's on the page**
- **Hero:** the tagline "Slow dough, hot oven." and three large buttons: pre-order, tap-to-call 555 0142, and see the menu.
- **Hours and address:** a table of the hours, with today's row highlighted from the visitor's device clock. The card beside it has the address, a tap-to-call phone link and a tap-to-email link.
- **Menu:** the six items with prices, laid out as cards. Only the sourdough loaf has a description, because the brief gives none for the others.
- **Pre-order form:** name, phone, pick-up date, items and an optional note. It shows an error under each required field that's missing or wrong, plus a summary at the top, and a success message on submit. Nothing is sent anywhere. The success is simulated in the browser, as the brief allows.
- **No invented content:** there are no photos, reviews, awards, owner bio, suppliers, allergen claims or delivery. The footer says the business is fictional.

**Design decisions**
- **Phone first:** the navigation bar stays at the top and links to the three sections that matter. All buttons and inputs are at least 44 px tall, and the buttons go full width on small screens.
- **Easy to read:** body text is 20 px. The colours are warm cream, dark brown and an ember-orange accent, all with strong contrast. Headings are in a serif font and body text in a system font, so nothing loads from outside.
- **Form rules beyond "required":**
  - The date picker only offers tomorrow onwards.
  - Mondays are rejected.
  - A date whose 18:00-the-day-before cut-off has already passed is rejected.
  - The phone number must look like a phone number.
  - Errors are written in plain language.
- **Accessibility:** it has a skip link, a visible focus outline, proper labels and `aria-invalid`/`aria-describedby` on the fields. The error summary takes focus and links to each field, the success message is announced to screen readers, and animation is turned off if the visitor prefers reduced motion.
- **No "open now" badge:** it would depend on the visitor's time zone, and the brief gives none. I highlight today's row instead.

**Checks I ran**
I ran a Playwright script in Chromium at 375 px and 1280 px wide. It confirmed:
- The page has no sideways scrolling and no console or page errors.
- Submitting an empty form shows four errors and moves focus to the summary.
- A bad phone number and a Monday date each give the right message.
- A valid submission shows the success message and clears the form.
- Today's row is picked up.

I also looked at the full-page phone screenshot, which led me to stop the opening times wrapping onto two lines. After that fix I re-ran the script and it passed, but I didn't look at a new screenshot.

**Checks I did not run**
- No screen reader testing.
- No automated accessibility audit such as axe or Lighthouse.
- No browsers other than Chromium.
- No contrast-ratio measurements. The colours were chosen by eye to be high contrast.