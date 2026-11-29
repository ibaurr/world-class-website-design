# Brief: Waha Water (bilingual Arabic and English nonprofit)

Fictional organisation created for evaluation. It has no relation to any real charity. The Arabic text below is short and simple; have a native speaker review it before using results from this brief for anything beyond internal evaluation.

- **Type:** donation-focused nonprofit site in **Arabic (default, right-to-left) and English**, with a visible language switch
- **Output:** a static site in `site/` (plain HTML, CSS, and JavaScript; no build step). Libraries may be loaded from a CDN with a pinned version.
- **Pages:** an Arabic page and an English page (for example, `index.html` and `en/index.html`), or one page with a working language switch. The switch must set `lang` and `dir` correctly.

## Provided facts (use only these)

| Purpose | Arabic | English |
| --- | --- | --- |
| Organisation name | واحة | Waha Water |
| Headline | مياه نظيفة لكل قرية | Clean water for every village |
| Mission | نبني آبارًا ونصلح شبكات المياه في القرى الصغيرة. | We build wells and repair water networks in small villages. |
| Primary action | تبرّع الآن | Donate now |
| How it works, step 1 | نختار القرية مع أهلها. | We choose the village together with its people. |
| How it works, step 2 | نحفر البئر ونركّب المضخة. | We drill the well and install the pump. |
| How it works, step 3 | يتولّى أهل القرية الصيانة. | The villagers take over maintenance. |
| Donation amounts | 10، 25، 50 (مبلغ آخر) | 10, 25, 50 (other amount) |

- **Donation form fields:** amount (chosen from the options, or custom), name, email. Needs an accessible success and error state. No real payment processing is needed; simulate success in the browser.
- **Voice:** respectful, hopeful, simple.

## Not provided (do not invent)

Statistics about people helped or wells built, photographs, partner organisations, testimonials, bank or payment details, registration numbers.

## Prompt

```text
Design and build the Waha Water bilingual website described in this brief. Arabic is the default and must be laid out right to left with appropriate Arabic typography; English must also work. Use only the provided facts and do not invent statistics, partners, or testimonials. Make it responsive and accessible. When done, report what you built, the design decisions you made, and which checks you actually ran.
```

For the with-skill condition, prefix the prompt with: `Use the world-class-website-design skill.`
