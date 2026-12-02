I built the Salt & Ember site as a single page: `site/index.html`, `site/styles.css` and `site/script.js`. It has no build step, and the only external load is Google Fonts (Young Serif and Atkinson Hyperlegible). The skill's automated check passes, but I only looked at the 1440px and 320px screenshots.

## What's on the page
- **Header:** the brand, links to Hours, Menu and Pre-order, and a Call 555 0142 button.
- **Hero:** the tagline, the address, and a panel that says "Open now" or "Closed right now, opens tomorrow at 7:30". It works this out from the visitor's device clock, not the bakery's.
- **Hours and Find us:** a table with today's row highlighted, plus the address, a tap-to-call phone link and a tap-to-email link.
- **Menu:** the six items with prices. Only the sourdough has a description, because the brief gives none for the rest. Prices carry no currency symbol, since none was provided.
- **Pre-order form:** name, phone, pick-up date, items and an optional note.
- **Footer and phone dock:** a repeat of the key details, and on phones a fixed bottom bar with Hours, Menu, Pre-order and Call.

## Design decisions
- **Concept:** a bakery ticket. A warm flour-coloured ground alternates with dark "oven-night" bands, with ember red as the one accent. Brick red replaces the usual peach or orange.
- **Fonts:** Young Serif for headlines. Atkinson Hyperlegible for text, because it was designed for low-vision readers and the owner said many customers are older. Its zeros are slashed, so times read as "7:30–16:00" with a slash through each zero. That is a legibility feature, but you may want to look at it.
- **Readability:** body text is at least 18px and scales up, targets are at least 44px tall, and input text is 18px (which also avoids iOS zoom).
- **Phone use:** the hours, address, menu and form are each one tap from the bottom dock. The hours and address sit in the second screen of the page.
- **Menu layout:** a priced list with dotted leaders instead of cards.
- **Motion:** native smooth scrolling and a small button lift. Both are switched off under reduced-motion. I added no scrolling library and no scroll-driven effects.
- **Facts:** no photographs, reviews, awards or allergen claims.
- **Form rules:** the earliest date is tomorrow, or the day after once it is past 18:00. Mondays are rejected.
- **Form messages:** each required field has its own error message, and a summary at the top links to each one. On success the form is replaced by a confirmation. That confirmation says nothing was actually sent and points to the phone and email, because the form is simulated.

## Checks I ran
- **Automated skill check (`check_site.py`):** 31 passed, 0 failed, 0 warnings on the final run. It covers overflow at 320, 768 and 1440px, semantics, contrast, keyboard focus, content without JavaScript, reduced motion and links.
  - The first run flagged the email address splitting across lines at 320px. I fixed that, and the phone dock label wrapping too.
- **Form in a real browser (Playwright at 390px):**
  - Submitting empty showed all four error messages and focused the summary.
  - A Monday date was rejected with the right message.
  - A valid Tuesday submission showed the success message and moved focus to it.
  - No console errors or failed requests.
- **Screenshots:** I looked at the 1440px and 320px full-page screenshots. I did not view the 768px one.

## Not done
- **Design research:** it was thin. I fetched siteinspire and minimal.gallery, but the fetch tool returned only page structure, so I can't give a real reference table. I used the skill's divergence step only to steer away from my default cream-and-terracotta idea. The final choices are my own.
- **Not verified:**
  - Screen readers (VoiceOver or NVDA).
  - Real touch devices.
  - Safari and Firefox.
  - Keyboard tabbing and the open/closed logic at different times of day, beyond what the automated check covers.
- **Fonts offline:** if Google Fonts can't load, the page falls back to Georgia and system sans-serif.