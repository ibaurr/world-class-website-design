I built the site in `/work/site/`: `index.html`, `styles.css` and `script.js`. It is a single page with no build step.

## What I built
- **Top of the page:** the tagline as the headline, a "Pre-order for pick-up" button and a "Call 555 0142" button. Beside them is a dark panel that says "Open now until…" or "Closed now. Opens tomorrow at…", with the address, phone and the 18:00 pre-order cutoff.
- **Opening hours:** a table with today's row highlighted. Monday shows as closed.
- **Menu:** the six items with dot-leader prices. The sourdough shows "24-hour ferment". I gave the other five no descriptions because the brief didn't provide any.
- **Pre-order form:**
  - Fields: name, phone, pick-up date, items and an optional note.
  - Errors: each required field has its own error message, plus a summary at the top whose links jump to the fields.
  - Success: a thank-you message appears and the form is replaced.
  - Date rules: the date picker blocks today and past dates, and rejects Mondays and anything past the 18:00 cutoff the day before.
- **Find us:** address, phone and email, then a footer.
- **On phones:** a fixed bottom bar with Call, Hours, Menu and Pre-order. All tap targets are at least 44px tall, and body text is 18–20px.

## Design decisions
- **Concept:** type-led, because there are no photographs to use. I styled it like a bakery's daily board, with a flour-white ground, an oven-dark panel and one ember-red accent.
- **Fonts:** Besley for headings and Geologica for body text, loaded from Google Fonts with Georgia and system-ui as fallbacks. I rejected my obvious first answer (Fraunces, cream and terracotta) because it is the common default.
- **Accent contrast:** the red is deep enough that white text on it passes contrast.
- **Layout and motion:**
  - Neighbouring sections use different layouts: hero, a sticky-heading split for hours, a ruled list for the menu, a sticky-heading split for the form, then a dark contact block.
  - Smooth scrolling is native CSS, with no library, and the only motion is a short entrance fade.
  - Both are turned off under `prefers-reduced-motion`.
- **Facts:** I added no reviews, awards, photos, allergen claims or delivery. The success message says the form doesn't send anything yet and gives the phone number for urgent orders. The brief only asked for simulated success, so I added that note rather than imply an order was placed.

## Checks I ran
- **`check_site.py`:** 31 passed, 0 warnings, 0 failed. It covers overflow at 320, 768 and 1440 wide, semantics, contrast, keyboard focus, content without JavaScript, reduced motion and links.
- **Playwright form test at 375px wide:**
  - Empty submit gave four errors, and focus moved to the summary.
  - A bad phone number and a Monday date were rejected.
  - A valid order showed the success message and moved focus to it.
  - There were no console errors.
- **Screenshots:** I looked at the 1440 and 320 wide renders. That showed the hours and header wrapping at 320, which I fixed, and 320 and 375 wide both show no horizontal scroll.

## Not done or not verified
- **Browsers and devices:** I tested in Chromium only, with no real phone, Safari or screen reader. I did not test scrolling with mouse wheel, trackpad or touch.
- **Reference research:** I did not inspect any external reference sites, so there is no reference-comparison table. The design came from the skill's divergence tool and my own choices.
- **Fonts:** if Google Fonts is blocked, the page falls back to Georgia and system-ui. I did not test that case.
- **Status and date check:** the "open now" status and the pre-order date check use the visitor's own clock, not the bakery's.
- **Font licences:** I did not confirm the licences on the font pages.