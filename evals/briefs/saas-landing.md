# Brief: Tallyfox (B2B SaaS landing page)

Fictional brand created for evaluation. It has no relation to any real company.

- **Type:** conversion-focused product landing page
- **Output:** a static site in `site/` (plain HTML, CSS, and JavaScript; no build step). Libraries may be loaded from a CDN with a pinned version.
- **Pages:** `index.html` is required. Additional pages are optional.

## Provided facts (use only these)

- **Product:** Tallyfox reconciles invoices against bank transactions for small finance teams.
- **Audience:** finance managers at companies with 10 to 200 employees.
- **Value proposition:** close the month-end books in hours, not days.
- **Features:** automatic matching of invoices to bank lines; a review queue for unmatched items; an audit trail of every match; CSV and PDF export.
- **Integrations (names only, no logos):** works with CSV bank exports and common accounting software exports.
- **Pricing:** Starter 49 per month (1 user, 500 matches); Team 149 per month (5 users, 5,000 matches); Business, contact sales.
- **Call to action:** Start a 14-day free trial (links to `#signup`).
- **Signup form fields:** work email, company name, number of employees (choose one: 1 to 10, 11 to 50, 51 to 200).
- **Voice:** calm, precise, a little dry. No hype.

## Not provided (do not invent)

Customer logos, testimonials, statistics about customers, awards, security certifications, founding story, team photos, product screenshots. If the page needs a product visual, build it from the facts above (for example, a diagram of matching) and do not pretend it is a real screenshot.

## Prompt

```text
Design and build the Tallyfox landing page described in this brief. Use only the provided facts and do not invent customers, statistics, testimonials, or certifications. Make it responsive and accessible. When done, report what you built, the design decisions you made, and which checks you actually ran.
```

For the with-skill condition, prefix the prompt with: `Use the world-class-website-design skill.`
