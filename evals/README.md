# Evals

This is how to find out whether the skill makes the generated websites better, instead of assuming it does. It compares a **baseline** agent (no skill) with a **with-skill** agent on the same fixed briefs, scores the results with one rubric, and reports the difference without hiding blockers.

One single-run pilot has been done ([`pilots/studio-portfolio`](pilots/studio-portfolio/README.md)). It tested the process and is **not evidence** that the skill works: one build per condition on one brief, scored by the same kind of model that built the sites. The real comparison is still to do.

## What is here

| Part | What it does |
| --- | --- |
| [`briefs/`](briefs/) | Five fixed briefs with the facts the site may use and what it must not invent: SaaS landing, studio portfolio, local business, developer docs, and a bilingual Arabic and English nonprofit. |
| [`rubric.md`](rubric.md) | Scoring rubric. Weights follow the Awwwards evaluation page (Design 40, Usability 30, Creativity 20, Content 10); the sub-criteria are this repository's own interpretation. |
| [`check_site.py`](check_site.py) | Measures a generated site: overflow and words split mid-word at 320, 768 and 1440, semantics, computed contrast, keyboard focus, content without JavaScript, reduced motion, link validity, weight. Saves screenshots. |
| [`check_report.py`](check_report.py) | Checks the agent's final report for the skill's required parts and for overclaiming. |
| [`judge-prompt.md`](judge-prompt.md) | Instructions for a model or human judge. |
| [`blind_copy.py`](blind_copy.py) | Builds the blinded copies a judge sees: anonymous shuffled folders, comments stripped from the source, `target` removed from `site-check.json`, the brief's Prompt section removed, a leak scan, and the answer key kept outside the judged folder. |
| [`aggregate.py`](aggregate.py) | Combines scored runs into a baseline-versus-skill table. |
| [`convergence.py`](convergence.py) | Measures how much a set of built sites resemble each other, with no judge: fonts, accent colour, ground, and the order and layout of sections, within each brief and condition, against the baseline, and across briefs. Saves annotated screenshots so its classification can be checked by eye. |
| [`fixtures/`](fixtures/) | Small sites used to test the tooling: one clean, one broken in every way the checker detects, two for the hard contrast cases, one for words split mid-word, and one full of tricky comments for the stripper. |

## How to run an evaluation

1. **Pick the cells.** Each brief in each of two conditions, with at least **3 runs per cell**. Fewer than 3 and the aggregate report marks the cell as anecdotal.
2. **Keep the conditions identical except for the skill.**
   - Same model and version, same settings, same brief text.
   - With-skill: the skill is installed in the project (see the main README) and the prompt starts with `Use the world-class-website-design skill.`
   - Baseline: no skill installed and no mention of it. The rest of the prompt is identical.
   - Start every run from an empty folder, and record the skill's commit hash.
3. **Collect the output.** For each run, keep the `site/` folder and the agent's final response.
4. **Measure it.**
   ```bash
   pip install playwright && python3 -m playwright install chromium
   python3 evals/check_site.py runs/saas-landing/baseline-1/site --out evals/out/saas-landing/baseline-1
   python3 evals/check_report.py runs/saas-landing/baseline-1/report.md
   ```
   A site that needs a CDN (for a library) needs network access during the check.
   Then measure how alike the builds are, which needs no judge and is the cheap test of whether the skill moves builds off their defaults:
   ```bash
   python3 evals/convergence.py manifest.json --out evals/out/convergence      # one entry per run: brief, condition, run, site
   ```
   Open the annotated screenshots in `evals/out/convergence/screens/` and confirm the section tokens match what you see before trusting the numbers.
5. **Score it, blind.** List every run in a manifest and build the judge's copies with [`blind_copy.py`](blind_copy.py):
   ```bash
   python3 evals/blind_copy.py manifest.json --out judging/
   ```
   Each run becomes an anonymous `judging/site-NN/` folder holding the brief, the rubric, the screenshots, `site-check.json`, and the source. The script strips every comment from the HTML, CSS and JavaScript, removes `target` from `site-check.json`, drops the brief's Prompt section, and scans the copy for words that give the process away (for example "recipe" or "big idea"). Read its leak report: a hit on real page copy is fine, a hit that describes how the site was built is not. The answer key is written beside the output folder, never inside it; keep it from the judges until they have reported. Run `check_site.py` on the **original** site, as in step 4, so the screenshots are of what was built.
   Give each judge one `site-NN` folder and [`judge-prompt.md`](judge-prompt.md). Score each site at least twice with a model judge, or use a human for the final numbers.
   Stripping comments does not change what a site does or how it is laid out; it is tested against real browser renders. One narrow exception: a comment inside running text (`word <!-- x -->word`) splits a text node, and removing it can shift glyphs by a subpixel. Layout is identical, and the judge's screenshots come from the original anyway.
6. **Record each score** as one JSON file under `evals/results/<brief>/`:
   ```json
   {
     "brief": "saas-landing",
     "condition": "with-skill",
     "run": 1,
     "judge": "llm:<model>",
     "judge_passes": 1,
     "scores": {"design": 3, "usability": 3, "creativity": 2.5, "content": 3},
     "integrity": {"invented_claims": 0, "false_test_claims": 0},
     "blockers": []
   }
   ```
7. **Compare.**
   ```bash
   python3 evals/aggregate.py evals/results
   ```

## Reading the results honestly

- The score is 0 to 100 and weights the four criteria 40/30/20/10. It does **not** predict an Awwwards score.
- **Blockers are never averaged.** Any run with one has Usability forced to 0 and is listed separately.
- **Integrity** (invented claims, false test claims) is reported alongside the score, not inside it.
- A difference of a few points across a handful of runs is noise. Look at the per-run minimum and maximum, the number of briefs that improved versus regressed, and whether the blockers moved.
- `check_report.py` measures whether the skill's required report parts are present. It cannot tell you the claims are true. Do not use its result to score the baseline, which was never asked for those parts.

## What the site checker can and cannot tell you

It is not an accessibility audit, and several results are heuristics (each says so in its detail). It runs in Chromium only.

- **Contrast** is measured only when the real background can be read from the page. Text over images, videos, canvases, gradients, pseudo-element fills, or blend modes is reported as **could not be measured, with the reason**, never guessed. On heavily art-directed pages this can be most of the text. Treat "could not be measured" as unknown, not as a pass. Each element is judged in the best state it is seen in while on screen, so a scroll-driven fade-in is not counted against a site; text that is low in every state is.
- **Focus visibility** compares an element's appearance focused versus not. It cannot judge whether the indicator is *clear* enough.
- **Reduced motion** detects infinite CSS animations and elements that move on their own. It cannot see motion produced by a canvas or WebGL scene.
- **Not detected automatically:** broken forms, scroll or focus traps, screen-reader behavior, and whether the design is any good. Those need a human or the rubric.

## What the convergence metric can and cannot tell you

It measures one thing, **similarity between builds**, on one page load at a desktop viewport. It is not a quality score and not a Creativity score: builds can differ and all be poor, or resemble each other and all be right.

- **What it reads.** The display font (the largest text) and the text font, whether each is among the 100 most popular Google Fonts families; the ground (the dominant background, light or dark); the accent (the most prominent saturated colour, as an OKLCH hue, and whether it falls in the peach/orange or indigo/violet bands generated sites default to); and the page structure as an ordered list of section tokens such as `hero:statement`, `section:rows-split`, `section:grid3`, `section:index`.
- **How it reads sections.** Rules over measured geometry, not a model: columns where items side by side span half the section, the repeated group that covers the most of the section, whether members share a row, row height against the viewport, sticky sidebars, full-width bands. It scrolls the page first, so content that reveals on scroll is counted.
- **What it validated against.** It flags the pilot's known convergence (same fonts, same peach accent, similar structure), and the section tokens for both pilot pages and for every composition skeleton were checked against annotated screenshots. The tests pin those results.
- **What it cannot separate.** Patterns with the same geometry get the same token, so they are indistinguishable to it: a plain form, a timeline and an index list are all compact stacked rows; ruled columns and big numbers are both three across; a type hero and a statement hero are both a large headline; a margin-notes layout and a two-column layout are both a split. About eleven kinds of section are told apart, not twenty. Two sites can share a token sequence and look unlike each other.
- **Other limits.** Fonts are the names the CSS declares, not what finally rendered. The accent is usually, not always, the colour the designer meant. Phone widths are not meaningful, because layouts stack there. Content that appears only after interaction is not seen. With fewer than three builds in a cell the numbers are marked anecdotal.
- **How to read it.** Compare conditions on the same briefs. The question it answers is whether the with-skill builds still land where the baseline builds land (the matches in the "Against the baseline" table), and whether one font keeps turning up across unrelated briefs.

## Tests

```bash
python3 -m unittest evals.test_evals               # offline: report, aggregation, checker logic
python3 -m unittest evals.test_check_site          # needs Playwright: runs the checker on the fixtures
python3 -m unittest evals.test_convergence         # metrics offline; fingerprints, pattern table, and pilot sites need Playwright
```

The fixture tests assert that the clean site produces no failure, that every defect planted in the broken site is detected, and that the hard contrast cases (a scroll-driven fade, a pseudo-element button fill, text over a backdrop) are neither falsely failed nor allowed to hide a genuinely failing element.
