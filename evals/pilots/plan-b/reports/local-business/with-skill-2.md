I built the Salt & Ember Bakehouse site as three plain files: `site/index.html`, `styles.css` and `script.js`. There's no build step and no libraries. The only external request is Google Fonts (Caprasimo and Albert Sans), which is unpinned.

## What's on the page
- **First screen:** the tagline in large type, with opening hours, address and a "Call 555 0142" link directly below it. Two buttons follow, "Pre-order for pick-up" and "See the menu". On a 375px phone the hours and address show without scrolling, though the phone link sits just under the fixed bottom bar and you scroll a little to reach it.
- **Menu:** the six items in a grid with prices. Only the sourdough has a description ("24-hour ferment"), because the brief gave none for the others. Prices have no currency symbol, because none was given.
- **Come by:** a full hours table, the address, phone and email. Today's row is highlighted using the visitor's device clock. I did not add an "open now" status, since the bakery's time zone is unknown.
- **Pre-order form:** name, phone, pick-up date, items and an optional note. The four required fields each show their own error message, with a summary at the top that links to each field. It also rejects Mondays and dates past the 18:00-the-day-before cutoff. On success it shows a message. The message says nothing was sent and points to the phone and email, because the form is simulated.
- **Phone layout:** a fixed bottom bar with Call, Hours, Menu and Pre-order, and a footer with the contact details.

## Design decisions
- **Direction:** type-led, since there are no photographs. The idea is a bakery's hand-painted shop sign, with ruled lines instead of cards. I rated it restrained, with no signature moment.
- **Type:** Caprasimo for headings and prices, Albert Sans for text. Body text is 18–20px, with a 3.25rem minimum height on tap targets.
- **Colour:** a rose accent on a blush background, from the script's dealt palette (contrast ratios computed in code). Ink on background is 12.4:1.
- **Obvious answer I avoided:** cream, terracotta and a Fraunces-style serif. I rejected the dealt Besley/green and Limelight/magenta directions as too civic or too theatrical.
- **Motion:** native smooth scrolling that turns off under `prefers-reduced-motion`. No scroll library and no pinned sections.

## Checks I ran
- The skill's `check_site.py` passed 31 checks with 0 failures and 0 warnings. It covers overflow at 320, 768 and 1440px, semantics, contrast, keyboard focus, content without JavaScript, reduced motion and links.
- My own Playwright script at 375px:
  - Empty submit produced 4 errors and focused the summary.
  - A bad phone number, a past date and a Monday each gave the right message.
  - A valid Tuesday produced the success message.
  - There was no horizontal overflow and no console errors.
- I looked at screenshots of the 375px and 1440px top of the page.

## Not verified
- I did not look at the error and success screenshots or the lower sections by eye. The checker saved screenshots at the sizes above.
- I did not test with a real screen reader. The form errors use `role="alert"` and `aria-invalid`, so they should be announced, but that is untested.
- I did not test touch input or other browsers. Chromium only.
- I did not test the fonts loading, since the sandbox may be offline. The fallbacks are Georgia and system sans.
- The date rules use the visitor's device clock, not the bakery's.

## Research
I did less than the skill asks. I read one page properly: [Designerly's Demel's article](https://designerly.com/demels), a second-hand description of a Vienna bakery site. A [Webflow bakery roundup](https://webflow.com/blog/bakery-websites) failed to load, and a web search returned only snippets.

| Reference | Observed | Adapted | Why |
|---|---|---|---|
| [Demel's (via Designerly)](https://designerly.com/demels) | A strong serif wordmark over a plain sans, a single warm colour, a few nav items, and a text-only menu | A display serif and a sans, one accent, three nav links, and a text-only menu | Suits a site with no photographs |
| Search snippets (not inspected pages) | Advice to keep hours and location visible and the menu scannable | Hours and address on the first screen, plus the bottom bar | Practical information first |

I did not run `analyze_site.py` on any reference.

Files are in `/work/site`; the QA output and screenshots are in `/work/qa`.