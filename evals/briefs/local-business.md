# Brief: Salt & Ember Bakehouse (local business)

Fictional business created for evaluation. It has no relation to any real company.

- **Type:** small-business website where visitors need practical information fast
- **Output:** a static site in `site/` (plain HTML, CSS, and JavaScript; no build step). Libraries may be loaded from a CDN with a pinned version.
- **Pages:** `index.html` is required. A separate menu or contact page is optional.

## Provided facts (use only these)

- **Business:** Salt & Ember Bakehouse, a neighbourhood bakery with a small seated cafe.
- **Tagline:** "Slow dough, hot oven."
- **Address:** 14 Mill Lane, Harbourtown (fictional). **Phone:** 555 0142. **Email:** hello@saltandember.example.
- **Hours:** Tuesday to Friday 7:30 to 16:00; Saturday 8:00 to 15:00; Sunday 8:00 to 13:00; closed Monday.
- **Menu highlights (name, short description, price):**
  - Sourdough loaf, 24-hour ferment, 6.50
  - Cardamom bun, 3.75
  - Seeded rye, 7.00
  - Salted caramel tart, 4.50
  - Filter coffee, 3.00
  - Flat white, 3.80
- **Pre-order form fields:** name, phone, pick-up date, items (free text), a note. Pre-orders are collected until 18:00 the day before. Submitting the form needs a success message and a clear error message for each required field. The form does not need a real backend; simulate success in the browser.
- **Accessibility note from the owner:** many customers are older and use phones; text must be easy to read.
- **Voice:** warm, direct, a little playful.

## Not provided (do not invent)

Photographs, reviews or ratings, awards, owner biography, supplier names, allergen claims, delivery services.

## Prompt

```text
Design and build the Salt & Ember Bakehouse website described in this brief. Make the opening hours, address, menu, and pre-order form easy to find and use on a phone. Use only the provided facts and do not invent reviews, awards, or photographs. Make it responsive and accessible. When done, report what you built, the design decisions you made, and which checks you actually ran.
```

For the with-skill condition, prefix the prompt with: `Use the world-class-website-design skill.`
