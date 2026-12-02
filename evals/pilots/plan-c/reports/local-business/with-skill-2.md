The Salt & Ember Bakehouse site is built in `/work/site/`: one page, `index.html`, plus `styles.css` and `script.js`. There is no build step and no JS library. The only external load is Google Fonts (Bagel Fat One and Onest), which is not version-pinned.

## What's on the page
In order: hero, today strip, menu, short story, pre-order form, address band, opening hours, footer.
- **Phone access:** a fixed bottom bar with Menu / Hours / Pre-order / Call, plus a Call link in the header.
- **Today strip:** an "Open now, until 16:00" or "Closed now, opens tomorrow at 7:30" line, the address, the phone number and the email. Today's row is highlighted in the hours table. These use the visitor's device clock, and the page says so.
- **Menu:** all six items with the facts you gave. The sourdough carries "24-hour ferment" and nothing else is added. Prices have no currency symbol because none was provided. Each item has an Add button that puts it into the form, for example "2 x Seeded rye".
- **Pre-order form:**
  - Name, phone, pick-up date and items are required, each with its own error message, plus an error summary that links to the fields. The note is optional.
  - The date check rejects Mondays and anything past the 18:00-the-day-before cutoff.
  - Success hides the form and shows a summary with a "make another" button.
  - Nothing is actually sent. The success message says "Demo only" and points to the phone number. Remove that line if you wire up a real backend.

## Design decisions
- **Big idea:** a bakery counter slip. The menu is a priced list, the hours are a ruled table, and the headline is chunky and warm. The ambition is expressive, with one signature moment: an ember underline that draws under "hot oven." plus a live open/closed status.
- **No photographs:** since none were provided, the look is type-led, with a simple line-drawn loaf and no stock imagery. There are no reviews, awards, owner story, suppliers, allergen claims or delivery.
- **Readability for older customers:** body text is 19–21px, tap targets are at least 48px, inputs are 18px, and the ink-on-paper colours are high contrast.
- **Fonts and colours:** the random draw (seed 388447500) assigned a technical monospace display face on a cool blue-grey ground. I overrode those two parts because your brief says warm and playful, and took the type and colour from the next direction. The result is Bagel Fat One with Onest, warm paper, a teal accent and a rust-coloured "ember" colour. I kept the assigned page layouts.
- **Rejected default:** I turned down a cream-and-peach look with a serif display face.
- **Motion:** native smooth scrolling only, with no scroll hijacking. All animation stops under reduced-motion.

## References
These were measured with the skill's site analyser.

| Reference | Observed | Adapted | Why |
|---|---|---|---|
| tartinebakery.com (measured) | PitchSans, 16px body, warm off-white `#fdf9f5`, near-black text, smooth scroll, 0.3s ease | Warm paper ground with near-black ink, simple 0.15–0.3s eased transitions | A bakery site that stays plain and readable |
| gailsbread.co.uk (measured) | BasisGrotesque and Sprig, `#f5f5ed` ground, `#121212` text, red `#cf2030`, a visible "Visit us" nav item | One strong warm accent (my rust), and Visit and hours reachable straight from the nav | Practical details one tap away |

Both references lean on photography, which I did not copy since I have none. A third site (bakerbrosbakery.com) timed out, so I did not use it.

## Checks I ran
- **Skill site checker** (`check_site.py`): 33 passed, 0 failed, 0 warnings. This covers overflow at 320, 768 and 1440 pixels, semantics, contrast, keyboard focus, content without JavaScript, reduced motion, links and structure. My first draft had two structure warnings (neighbouring sections laid out alike), which I fixed by reordering the sections and adding the address band.
- **Playwright script of my own** at 375px with a mocked clock:
  - The status text is correct for Saturday 17:30, Tuesday 06:00, Tuesday 10:00, Sunday 13:00 and Monday.
  - The Add button increments quantities.
  - Empty submit shows four errors, and focus moves to the summary.
  - A bad phone number, a Monday date and a too-late date each give the right message.
  - A valid submit shows the success panel and moves focus to it.
  - There were no console errors or failed requests.
  - I confirmed no horizontal overflow at 320, 768 and 1440.
  - I looked at screenshots at 1440 and 320, and at 375 for the hero, and fixed the hero headline wrapping, the "pick-up" word break and the "Call555" spacing.
- **Keyboard:** Tab order and the skip link work in the first eight stops.

## Not tested
- A real screen reader (NVDA, VoiceOver).
- Real phones, and Safari or Firefox. I only used Chromium.
- The page without JavaScript beyond the checker's pass. The form tells people to call, but I did not test it by hand.
- Pinch-zoom and 200% text size.
- Fonts depend on Google's servers. If they fail to load, the page falls back to system fonts.
- Hours and cutoff are judged on the visitor's own clock, since the town is fictional and has no time zone.