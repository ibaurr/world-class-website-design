I built the Salt & Ember site as a single page in `/work/site/`: `index.html`, `styles.css` and `script.js`. The automated site check passed 30 items with 1 warning and no failures. I did not do a manual screen-reader pass, so that part is untested.

## What's on the page
- **Hero:** the tagline "Slow dough, hot oven.", a live "Open now / Closed" line, a "Pre-order for pick-up" button, a "Call 555 0142" button and the address.
- **Opening hours and contact:** a dark band right after the hero with the hours table, address, phone and email. Today's row is highlighted.
- **Menu:** the six items as a price list with dotted lines to the prices. The only description is "24-hour ferment" on the sourdough, because that's the only one you provided. Prices have no currency symbol because none was given.
- **Pre-order form:** name, phone, pick-up date, items and an optional note. The 18:00-the-day-before cut-off is stated beside it.
- **Phone extras:** on phones a bar fixed at the bottom of the screen offers "Call us" and "Pre-order" at all times.

## Design decisions
- **Direction:** a warm paper background, near-black ink and one deep ember-red accent. This was the main departure from my first instinct, a cream-and-peach page with Fraunces. I drew three alternative directions with the skill's `diverge.py` script and kept only the type from one. I rejected a dark, magenta-accented direction and a Bodoni/rose one as wrong for a warm neighbourhood bakery. I also rejected the green index-hero direction.
- **Fonts:** Caprasimo for headings and Albert Sans for text, loaded from Google Fonts. Body text is 18–21px with generous line spacing, and buttons and fields are at least 56px tall.
- **No photos:** the page relies on type and colour instead. One small motion is the ember underline that draws under "hot oven." Smooth scrolling is native CSS, and both are switched off for reduced-motion users.
- **Form errors:** each required field shows its own message, and a summary at the top links to each problem field. Beyond "required", the form rejects Monday pick-ups, past dates, and tomorrow once the 18:00 cut-off has passed.

## Checks I actually ran
- **Automated site check:** no horizontal overflow at 320, 768 and 1440px, plus semantics, contrast, keyboard focus, reduced motion and links all passed. The one warning is that 89% of the text is visible with JavaScript off. The rest is the hidden success and error blocks, so all the practical information still shows.
- **Form test in Chromium at 390px:**
  - Submitting an empty form showed four errors and moved focus to the summary.
  - A Monday date was rejected.
  - A valid entry showed the success message with focus on it.
  - There were no console errors.
- **Screenshots:** I looked at the phone and desktop screenshots, and fixed the sticky header, which was too tall on phones.

## Not checked or limited
- I did not test on real phones, Safari or Firefox. I did not run a screen-reader pass, but the form fields, error messages and focus handling use standard accessible patterns.
- I did not run the keyboard-tab or scroll-feel checks by hand beyond the automated focus test.
- **Simulated form:** it sends nothing, but the success message reads as if the order was received. That's what the brief asked for. A real backend would need that wording kept honest.
- **Device clock:** the open/closed status and the cut-off check use the visitor's own clock, not Harbourtown time, and the page says so.
- **Fonts:** the page needs internet access to load the two fonts, and falls back to Georgia and system sans if it can't. The skill's required reference-comparison step needs web browsing, and I did none. I'm not claiming to have inspected any external sites; the direction came only from the skill's own tool.