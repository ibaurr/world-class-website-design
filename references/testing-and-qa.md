# Repeatable visual and functional evaluation

This skill repository contains instructions, not a runnable website. Its automated CI check validates skill structure and required guidance; it does **not** prove that a generated website passes accessibility, UX, or browser tests.

## A repeatable agent evaluation

For a website built with this skill, record the project URL/commit, baseline screenshots, viewport sizes, browser, and test outcomes. Run the following:

| Step | Test and evidence |
| --- | --- |
| 1. Launch | Install and run using the existing package manager/scripts. Record any errors and the tested commit. |
| 2. Responsive screenshots | Capture and inspect representative pages at 320px mobile, 768px tablet, and 1440px desktop widths. Add project-specific breakpoints. |
| 3. Routes and controls | Exercise navigation, primary CTA, menus, links, dialogs, and forms, including empty/invalid/success/failure states when available. |
| 4. Accessibility | Perform the explicit keyboard, focus, contrast, forms, screen-reader, and reduced-motion cases in [accessibility](accessibility.md). Use axe or equivalent as an additional tool, not as a substitute for manual checks. |
| 5. Typography/locales | Check text wrapping, font swaps, zoom and supported multilingual/RTL variants using [typography](typography.md). |
| 6. Performance | Run a suitable profiler or Lighthouse in a realistic build; document measured values and testing conditions. Prioritize layout stability, responsiveness, and media loading. |
| 7. Refine | Compare screenshots to the design brief, list the three most serious observable defects, fix them, and repeat the affected checks. |

A critical blocker includes an inaccessible primary flow, a broken route/form, missing essential content, or a trapping animation. Do not average such blockers away with visual scores.

## Run the site checker

`scripts/check_site.py` (in this skill's folder) automates the measurable parts of steps 2, 4, and 5. Run it once the first version renders, fix what it finds, and run it again.

```bash
python3 scripts/check_site.py path/to/site --out qa/site-check            # a folder containing index.html
python3 scripts/check_site.py http://localhost:3000 --out qa/site-check   # a running dev server
```

It needs Playwright (`pip install playwright && python3 -m playwright install chromium`). If it cannot be installed, say so in the report and perform those checks by hand; do not claim they passed.

It tests one page per run, so run it for each important page. It prints every check that did not pass, and saves `site-check.json` plus screenshots at 320, 768, and 1440 px and at five scroll depths. Open the screenshots; the numbers do not replace looking.

What it measures: sideways overflow at three widths; page language, title, viewport, headings, landmarks, image alt text, control names, and form labels; text contrast; whether keyboard focus is visibly different; how much text is visible with JavaScript off; infinite animations and self-moving elements under reduced motion; broken internal links; console and network errors; page weight; and page structure at 1440 px, which warns when neighbouring sections share a layout or more than one section is a sticky split (the [composition](composition.md) page rules 1 and 5). The structure check measures layout, not intent: an index list and a spec table are both rows of short items, so it counts them as one layout, because they also look like one. The detail names the sections by heading.

How to read it:

- A **failure** is something to fix. A **blocker** (overflow at 320, content invisible without JavaScript, no visible focus, an uncaught error, a failed load) must be fixed before you call the work done.
- **"Could not be measured"** is an unknown, not a pass. Contrast over images, video, canvas, gradients, or pseudo-element fills cannot be read from the page, so check those by eye at the lightest and darkest points behind the text.
- Several results are **heuristics** and say so. A visible-focus pass means focus looks different, not that it is easy to see.
- It does **not** test whether forms work, whether anything traps scrolling or focus, screen-reader output, other browsers, real devices, or whether the design is good. Those stay manual.

In the final report, list which checks failed and what you changed, which results were unmeasurable, and which manual checks you did not perform.

## Skill repository regression check

From this repository's root, run:

```bash
python3 scripts/check_skill.py
```

The checker uses the Python standard library. It validates the skill frontmatter, required reference paths, the design-research table contract, expected accessibility cases, and documented agent installation paths. GitHub Actions runs it for every pull request and pushes to main.

This is a **documentation contract test**. It intentionally does not claim a browser run or generated-site quality. When an actual site is available, apply the evaluation steps above and report real evidence.

## Reporting

For every review, include: pages/flows tested, viewport sizes, checks that passed, failures fixed, outstanding defects, and tests not executed due to missing tools or access.
