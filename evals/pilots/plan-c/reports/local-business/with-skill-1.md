I built the site as three files: `/work/site/index.html`, `styles.css` and `script.js`. It's one page with no build step. The site checker passes 33 of 33 with 0 warnings, and I ran the form tests myself. I did not visually review the tablet width, and the 768px and 1440px screenshots were only looked at in light mode.

## What I built
- **Hero:** "Slow dough, hot oven." with the address, "Open Tuesday to Sunday · closed Monday", and "Pre-order" and "Call 555 0142" buttons.
- **Hours:** a ruled table with all four rows.
- **Menu:** the six items with their prices. Only the sourdough has a description, because it's the only one the brief gives.
- **Pre-order form:** name, phone, pick-up date, items and an optional note, with the 18:00-the-day-before rule stated above it.
- **Find us:** the address in large type, plus call and email buttons.
- **Footer:** a large wordmark with the address, phone and hours repeated.
- **Phone extras:** a fixed bottom bar with Call and Pre-order on small screens, and a skip link.

Everything comes from the provided facts. There are no photos, reviews, awards or allergen claims. Prices have no currency symbol because the brief doesn't give one.

## Design decisions
- **Big idea:** a bakery lit by its own oven. Ambition is restrained, and there is no signature moment.
- **Type and colour:** Libre Caslon Display and Text, loaded from Google Fonts with Georgia as the fallback. The default is a dark warm ground with a saffron accent. A warm-paper light theme follows the visitor's system setting.
- **Readability for the owner's note:**
  - Body text is 19–21px.
  - Buttons and inputs are at least 56px tall.
  - Body text contrast is about 13:1 in dark and 14:1 in light.
  - There is no hamburger menu.
- **Seed assigned by the diverge script:** Direction C was assigned (seed 5502). I overrode two layout axes:
  - **Form:** I used a labelled form rather than the sentence-style form. Labels above fields are clearer for older and screen-reader users.
  - **Hours:** I used a table rather than the big-numbers pattern, because hours need exact rows.
- **Motion:** native `scroll-behavior: smooth`, no scrolling library, and a light fade-up on section headings. Content is visible without JavaScript or with reduced motion.

## Reference comparison
I ran the measuring script on gailsbread.co.uk and tartinebakery.com. I read their `teardown.md` files and did not open their screenshots. A first guessed URL didn't resolve and I dropped it.

| Reference | Observed (measured) | Adapted | Why |
|---|---|---|---|
| gailsbread.co.uk | Basis Grotesque and Sprig; `#121212` and `#f5f5ed` with a red accent; small caps-style labels | One warm accent on a near-black or cream ground; small uppercase labels | Strong contrast with a single accent suits a quick scan |
| tartinebakery.com | Pitch Sans; white and near-black with a cobalt and amber accent; smooth scrolling | Smooth scrolling only | It worked there, and native is enough |

Both are sans-serif sites. I chose a Caslon serif because the diverge script assigned it, not because of these references.

## Checks I ran
- **Site checker (Playwright):** overflow at 320, 768 and 1440px, semantics, contrast, keyboard focus, content without JavaScript, reduced motion, links and section structure.
- **My own form test at 375px:**
  - An empty submit gives four field errors and an error summary, and focus moves to the summary.
  - A short phone number and a Monday date are each rejected with their own message.
  - The date field rejects today.
  - A valid submit shows the success message and moves focus to it, and the reset button restores the form.
  - There were no console errors.
- **Screenshots I looked at:** the 1440px and 320px light renders, and the 375px dark render including the error state.
- **Contrast:** I computed it for both palettes. Text and accent are at least 4.8:1, and buttons and error text pass too.

## Limits
- **Not tested:** screen readers, a real touch device, mouse wheel and trackpad scrolling feel, and Safari and Firefox. I didn't visually review the tablet width (768px) beyond the checker.
- **Not checked visually:** the success state and the light-mode form states.
- **Form is simulated:** the success message says plainly that nothing is sent and asks people to call 555 0142.
- **Cut-off and clock:** the 18:00 cut-off uses the visitor's own clock, because the bakery's timezone isn't given.
- **Fonts:** they load from Google Fonts, so offline visits fall back to Georgia.