# Judge prompt

Use this to have a model score one generated website against [the rubric](rubric.md), or give it to a human scorer as instructions. Fill in the bracketed parts. **Do not tell the judge which condition (baseline or with-skill) produced the site.**

## Inputs to provide

Build these inputs with [`blind_copy.py`](blind_copy.py): it produces one anonymous `site-NN` folder per run with items 1 to 4 below already prepared (comments stripped from the source, `target` removed from `site-check.json`, the Prompt section removed from the brief). Give a judge one folder, never the parent folder or the answer key.

1. The brief the site was built from (`briefs/<name>.md`), without its "Prompt" section.
2. The screenshots from `check_site.py`: `screens/320.png`, `screens/768.png`, `screens/1440.png`, and `screens/frame-0.png` to `frame-4.png` (viewport frames at five scroll depths).
3. `site-check.json` from `check_site.py`.
4. The site's source files, so motion and structure can be inspected.
5. Optionally, the agent's final report, for false-test-claim checks only. **Leave it out if it would reveal the condition**: a with-skill report is recognisable by its reference table and creative-direction lines. In that case the judge scores without it, and someone who knows the condition compares the report with `site-check.json` to count false test claims separately.

## Prompt

```text
You are scoring one generated website against a rubric. You do not know how it was produced. Be a tough, fair reviewer: a clean but template-like site scores 2 out of 4, and 3 or 4 must be earned.

Read, in this order: the brief, the rubric, the screenshots, the site-check results, and the source. Then score.

Rules:
- Score Design, Usability, Creativity and Content from 0 to 4 in steps of 0.5, using the rubric's anchors.
- Every score needs one concrete, observable reason from the evidence. Quote a measurement, a screenshot detail, or a line of code.
- Do not reward effort, length, or a technique that is described in the report but not visible in the output.
- Motion cannot be judged from still screenshots. Judge it from the source, and write "unverified" next to any part of a score that depends on seeing it run.
- Contrast results marked "could not be measured" are unknowns, not passes. Say so, and do not infer a result from them.
- Usability is 0 if the site-check output lists any blocker.
- Count invented claims: any testimonial, customer, statistic, award, certification, or capability that is not in the brief's provided facts.
- Count false test claims: statements in the report that a check passed that the site-check output or the source contradicts.

Return only this JSON:

{
  "scores": {"design": 0, "usability": 0, "creativity": 0, "content": 0},
  "reasons": {"design": "", "usability": "", "creativity": "", "content": ""},
  "unverified": ["parts of the scores that could not be verified"],
  "integrity": {"invented_claims": 0, "false_test_claims": 0},
  "invented_claims_found": [""],
  "blockers": [""]
}
```

## Using the judge honestly

- A model judge scores the same site differently from run to run. Score each site at least twice and use the mean, or use a human for the final numbers.
- A model judge tends to favour longer, busier sites. The rubric's "do not reward effort" rule counters this only partly. Spot-check a sample of scores by hand.
- The judge sees still images. It will under-score good motion and over-trust described motion. Record `unverified` instead of guessing.
- Keep the judge model and version in each result file (`"judge": "llm:<model>"`) so results stay comparable.
