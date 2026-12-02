I built the Salt & Ember Bakehouse site as one static page: `site/index.html`, `site/css/style.css` and `site/js/main.js`. The automated site check finished with 32 passed, 0 failed and 1 structure warning that I left in place. I did not hand-test keyboard use, a screen reader or a real phone.

## What's on the page
- **Header:** a sticky header with links to Menu, Hours and Pre-order. On phones a fixed bottom bar offers "Call 555 0142" and "Pre-order".
- **Hero:** the tagline in very large type, then a live status line ("Open now, until 16:00" or "Closed now. Opens tomorrow at 7:30"). Buttons for Pre-order, the menu and calling follow. Address, phone and "Closed Mondays" sit under them.
- **Menu:** the six items as a ruled list with a dotted line to each price. Only the sourdough has a description, because it is the only one you gave.
- **Pre-order:** the form fields are name, phone, pick-up date, items and an optional note. Each required field has its own error message. The date field also rejects past dates, Mondays, and dates past the 18:00 cut-off the day before. Success replaces the form with a summary and a "make another" button.
- **A Monday line:** a dark band with "Mondays, the oven rests. Tuesday, it's hot again."
- **Visit:** hours, address, phone and email, with today's row highlighted. The address and contact details stay in view beside the hours on wide screens.
- **Footer:** contact details, hours and a note that the business and Harbourtown are fictional.

## Design decisions
- **Direction:** the generator assigned a literary, classical direction: Sorts Mill Goudy headings, Wix Madefor Text body, a rose accent on pale cool paper (seed 110674039). I used it unchanged.
- **Big idea:** a menu-board-and-timetable feel. Slow dough is a headline set in big type, and the practical details read like a printed list.
- **Signature moment:** the live open/closed line.
- **For older readers:** body text is 18px or larger, and body text uses the dark ink colour, not the greyer secondary one. Buttons and inputs are at least 52px tall. Required fields are labelled in words, and error text is bold with a "!" marker, so colour is never the only cue.
- **Motion:** smooth anchor scrolling, a slow pulse on the "open" dot, and nothing else. Both stop under reduced-motion. I did not add a scroll library.
- **Content you didn't give me:** there are no photos, reviews, awards, supplier names, allergen claims or delivery mentions.

## Checks I ran
- **Automated site check:** it covers overflow at 320, 768 and 1440px, semantics, contrast, keyboard focus, content without JavaScript, reduced motion, links and structure.
  - It first caught an uncaught JavaScript error, which I fixed.
- **Scripted browser test at 375px:**
  - Empty submit shows four error messages and focuses the first bad field.
  - A Monday date and a short phone number are rejected with specific messages.
  - A valid entry shows the success summary and moves focus to it, and the form comes back after "make another".
  - There was no horizontal overflow and no console errors.
- **Without JavaScript:** the hours table and content still show, and the form falls back to the browser's own required-field checks.
- **Visual review:** I viewed full-page screenshots at 1440 and 375px, and fixed the highlighted-row styling in the hours table afterwards.

## Limits and caveats
- **Open/closed and the date rules use the visitor's device clock,** not Harbourtown time. I didn't test the time-of-day cut-off cases.
- **The form sends nothing.** The success message says so, and gives the phone number for real orders.
- **Prices have no currency symbol,** because none was provided.
- **The structure warning remains.** The check says the menu and the pre-order section are both "lists of short rows". I made the pre-order a two-column layout, but the warning stayed; I think it is a heuristic false positive.
- **No dark mode.**
- **Mobile screenshots show the bottom bar mid-page.** That is a full-page capture artifact.
- **Fonts load from Google Fonts,** so there is no offline fallback beyond system serif and sans.

## Reference comparison

| Reference | Observed | Adapted | Why |
|---|---|---|---|
| gailsbread.co.uk (measured with the teardown tool and screenshot viewed) | Fonts: Sprig (display) and BasisGrotesque. Colours: `#121212`, `#f5f5ed`, `#cf2030`. A photo-led hero with a large script headline over the image, an announcement bar, and a nav that includes "Visit us". | I kept the idea of a big, expressive headline as the hero, but used type only with no photography. I made opening hours and a call button part of the first screen. | The brief has no photos, so the type has to carry the personality. Their "Visit us" link sits among many other nav items. |

I could not measure a second bakery reference: one site redirected and one timed out. I also did not read any design-gallery pages, so the table rests on one real measured site.