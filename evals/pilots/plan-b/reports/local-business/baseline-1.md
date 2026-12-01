I built the Salt & Ember site as a single page in `/work/site/`: `index.html`, `styles.css` and `script.js`. It is plain HTML, CSS and JavaScript with no build step and no external libraries.

## What's on the page
- **Hero:** the tagline "Slow dough, hot oven.", plus the address and a one-line summary of the hours. Pre-order and Call buttons sit right below.
- **Hours:** a table with Monday shown as closed. Next to it is a card with the address, phone and email. Phone and email are tappable links.
- **Menu:** the six items with their prices, and "24-hour ferment" on the sourdough.
- **Pre-order form:** name, phone, pick-up date, items and an optional note.
- **Find us and footer:** the address, phone, email and hours again.
- **Mobile bar:** on phones, a fixed bottom bar with Call, Hours, Menu and Pre-order.

## Design decisions
- **Easy reading for older phone users:**
  - Body text is 20px and the other text is larger still.
  - Buttons and the bottom bar are at least 52px tall.
  - Text is dark on a cream background.
  - Menu prices are bold.
  - Form fields have visible labels, with "(required)" or "(optional)" spelled out.
- **No photos, reviews, awards or other invented content:** the design relies on a warm palette, type and plain cards. The only copy I wrote myself is short and in the requested voice, for example "Pull up a chair if there's one free."
- **Hours and address on the first phone screen:** my first screenshot showed they weren't there, so I added the glance line to the hero.
- **No "open now" badge:** I can't know the visitor's timezone, and a wrong answer would be worse than none.
- **Form errors:**
  - Each required field has its own message in text with a warning symbol, not colour alone.
  - An error summary lists every problem and moves focus to itself on a failed submit. Each item links to its field.
  - Errors clear as soon as the field becomes valid.
- **Date rules:**
  - The earliest pick-up date is tomorrow, or the day after if it is already past 18:00.
  - Mondays are rejected, because the bakery is closed.
  - The cutoff uses the visitor's device clock.
- **Success message:** it appears in a status region that receives focus and names the pick-up date. The form is simulated, so nothing is sent anywhere, and `script.js` says so in a comment. The message reads as a confirmed order, so a real backend or an "we'll confirm shortly" wording would be needed before launch.
- **Other accessibility choices:** a skip link, a clear focus outline, a language attribute, `prefers-reduced-motion` support, and a layout that avoids horizontal scrolling.

## Checks I ran
I used Playwright with Chromium, from a script kept outside `site/`.
- **Layout:** the page has no horizontal overflow at 375px, 768px and 1280px, and there were no console or page errors.
- **Form errors:** submitting an empty form shows four separate error messages and focuses the error summary.
- **Date handling:** a Monday date is rejected with the right message, and tomorrow's date was accepted.
- **Success path:** a valid submission showed "Thank you, Sam! Your pre-order for Wednesday 2 December is in…". My script's own follow-up submit then hit the emptied form, which is why it printed `success: False`.
- **Screenshots:** I looked at the 375px screenshot and fixed the hours placement it revealed. I did not re-inspect screenshots after that fix. I only re-ran the overflow and error checks, which still pass.

## Checks I did not run
- Screen reader testing (VoiceOver, TalkBack or NVDA).
- An automated accessibility audit such as axe or Lighthouse.
- A colour-contrast measurement. I chose dark-on-cream and white-on-rust colours expecting good contrast, but I didn't compute the ratios.
- Real phones, and browsers other than Chromium.