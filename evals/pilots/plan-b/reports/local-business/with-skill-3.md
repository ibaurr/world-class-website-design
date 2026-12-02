I built the Salt & Ember site as a single page in `site/`: `index.html`, `styles.css` and `script.js`. There is no build step and no library. The only external dependency is Google Fonts. The automated checker passes 31 of 31, and I tested the form in a headless browser at phone width (390px).

## What's on the page
- **Hero:** "Slow dough, hot oven." with a status line (for example "Open now, until 16:00") and two buttons, Pre-order and Call.
- **Opening hours:** a table where today's row is highlighted, with the address beside it.
- **Menu:** the six provided items, grouped as Bread, Sweet and Coffee, with prices.
- **Pre-order form:** name, phone, pick-up date, items and an optional note.
- **Find us:** address, phone and email.

## Design decisions
- **Direction:** restrained. The idea is a neighbourhood bakery that is warm and plain-spoken. With no photographs allowed, type and colour carry the look: flour-cream ground, a deep "salt" blue for the hours and contact bands, and an ember-red accent. The loaf-scoring stripe under the hero is a small decorative nod.
- **Easy to read:** body text is 18–20px. Young Serif is used for headings and Atkinson Hyperlegible, a typeface built for low vision, for body text. Buttons and inputs are at least 56px tall.
- **Phone first:** a fixed bottom bar with Hours, Menu, Pre-order and Call keeps the key actions one tap away. On desktop it becomes a top nav.
- **Form:** each required field has its own error message, shown as inline text with a warning mark and also in a summary at the top. The summary links to each field and takes focus on a failed submit.
  - Date rules: past dates, Mondays and dates after the 18:00-the-day-before cutoff are rejected with specific messages.
  - Success: a thank-you message with a "Start another order" button.
  - Labelling: the success message says this is a demo and nothing was sent, because a plain "your order is in" would be false.
- **Content limits:** no invented photos, reviews, awards, allergens or delivery. Prices have no currency symbol because none was given. Only the sourdough has a description, since the others had none.
- **Motion:** native smooth scrolling and a short underline draw on "hot oven." Both switch off under reduced-motion. I didn't add a scrolling library because native scrolling was enough.

## Checks I ran
- **Automated checker:** 31 passed and 0 failed on the final run. It covers overflow at 320, 768 and 1440px, semantics, contrast, keyboard focus, content without JavaScript, reduced motion and links.
- **Browser test of the form:** empty submit shows 4 errors and focus moves to the summary. A Monday date, a past date, a successful submit and the reset button all behaved correctly. There were no console errors.
- **Screenshots I looked at:** the phone hero, hours, menu and error states, plus the desktop hero. I fixed the scroll position after a failed submit and the tight spacing under the hours heading.

## Not checked
- I did not use a real screen reader, a real phone or Safari, only headless Chromium.
- I did not test wheel, trackpad or touch scrolling on real devices.
- I did not review the full desktop page or the tablet layout by eye, only through the checker.
- The "Open now" status uses the visitor's device clock, not Harbourtown time. The page says so.
- Google Fonts needs a network connection, and the page falls back to Georgia and system fonts without one.

## Reference research
I could only open two gallery index pages, siteinspire.com and minimal.gallery, and the fetch returned structure but no styling data. I did not run the skill's measurement script on any reference sites. So the table is thin, and the visual direction came mainly from the brief and the skill's `diverge.py` tool, not from inspecting reference sites.

| Reference | Observed | Adapted | Why |
|---|---|---|---|
| minimal.gallery | Text-led page with a simple top nav and a plain footer | Four-link nav and a quiet footer | Practical information should come before decoration |
| siteinspire.com | Large headline over small labelled items | A big headline over plain, labelled sections | Clear hierarchy that works without images |

I rejected the obvious bakery look of a serif on cream with terracotta. I used `diverge.py` and took the idea of a type-led hero with ruled lists. I kept the colours and fonts that suited the owner's request for easy-to-read text.

The files are in `/work/site/`, and the checker screenshots are in `/work/qa/site-check/`.