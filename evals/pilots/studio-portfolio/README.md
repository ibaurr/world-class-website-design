# Pilot: studio portfolio, one run per condition

**This is a test of the evaluation process, not evidence that the skill works.** It has one build per condition on one brief, scored by judges that are the same kind of model as the builders. The difference it shows is about the size of the noise between two judge passes on the same site.

## What was run

- **Brief:** [`briefs/studio-portfolio.md`](../../briefs/studio-portfolio.md), chosen because it is where the skill's main claim (a distinctive, specific design) should show most.
- **Builders:** two general-purpose subagents of the same model (`claude-sonnet-5-5`), with the same brief text and the same tools, including a Python with Playwright and Chromium.
  - **Baseline:** the brief only.
  - **With skill:** told "Use the world-class-website-design skill" and pointed at a copy of the skill's files. The skill was read from that copy, not installed as an agent skill. The copy left out the rubric, the briefs, the judge prompt, and the fixtures, so the builder could not read the scoring criteria. It included `evals/check_site.py`.
- **Judges:** four independent subagents, two per site, each seeing one site and none of the other. They were given the rubric, the brief without its prompt, the screenshots and `site-check.json` from [`check_site.py`](../../../plugins/world-class-website-design/skills/world-class-website-design/scripts/check_site.py), and the site source. They were not given the builders' reports. Which site was A or B was decided by a coin flip, and the mapping was opened only after all four had reported.
- **Outputs kept here:** the sites ([`sites/`](sites/)), the builders' reports ([`reports/`](reports/)), the checker output ([`site-checks/`](site-checks/)), the raw judge scores ([`judge-passes.json`](judge-passes.json)), and the scored results ([`results/`](results/)). Local paths and the username were removed from the copies.

## Results

```bash
python3 evals/aggregate.py evals/pilots/studio-portfolio/results
```

| | Baseline | With skill |
| --- | --- | --- |
| Total (0 to 100), mean of two judge passes | 80.6 | 85.6 |
| Total per judge pass | 82.5, 78.8 | 83.8, 87.5 |
| Design (40%) | 3.25 | 3.50 |
| Usability (30%) | 3.25 | 3.50 |
| Creativity (20%) | 3.25 | 3.25 |
| Content (10%) | 3.00 | 3.25 |
| Automated site checks | 28 of 28 pass, no warnings | 28 of 28 pass, no warnings |
| Text elements whose contrast could be measured | 23 (64 could not) | 67 (14 could not) |
| Blockers | none | none |
| Invented claims | 1 | 0 |
| False test claims | 0 | 0 |
| Builder cost | about 79k tokens, 14 tool calls, about 4 minutes | about 157k tokens, 51 tool calls, about 17 minutes |

The with-skill site scored 5.0 points higher. The two judge passes on each site differ by 3.7 and 3.8 points, so the gap between conditions is about the size of the gap between two judges looking at the same site.

## What actually differed

These are observations from the reports, the checker, and the judges, not conclusions.

- **Both builders chose the same concept and fonts.** Each built the site around the growth rings of a hollow oak, set in Fraunces with Instrument Sans and Caveat for handwritten notes. The skill's "give every project its own identity" guidance did not change that. One pair of runs cannot say whether it ever does.
- **The with-skill builder used the checker and fixed what it found.** Its report says its first run failed on sideways overflow at 320px and a later one showed content hidden without JavaScript; it fixed both. The baseline builder had no checker and reported it did not measure contrast or test without JavaScript. I re-ran the checker on both sites and the results match what each report claimed.
- **The baseline had a visible flaw the checker cannot see.** Both judges noted that the long email link breaks mid-word at 320px ("hello@hollowoak.examp / le"). `check_site.py` tests for sideways overflow, not for words broken across lines, so it passed.
- **The baseline invented one capability.** Its contact copy says "work with people wherever they are", which the brief does not provide. I checked this in the source.
- **The with-skill site was easier to verify.** Far fewer of its text elements sat on images or gradients the checker cannot measure.
- **Neither had blockers**, and both scored the same on Creativity. Judges called both "a conventional portfolio layout" below the hero.
- **The with-skill builder hit a pitfall the recipes document.** It found by screenshot that an `IntersectionObserver` never fires on a fully clipped element, and fixed it by observing the parent. That is the problem the mask-image recipe warns about, so the guidance either did not reach that part of the build or was not applied in advance.
- **The skill roughly doubled the cost.** About twice the tokens and four times the wall-clock time, largely from research, teardowns, and QA runs.

## Why this does not show the skill works

- **One build per condition.** Builds of the same brief vary. Two runs cannot separate the skill from luck.
- **Judge noise.** The gap between conditions is about the same as the gap between two passes on one site.
- **Same model on both sides.** Builders and judges are the same kind of model, so a shared taste could favour what it would itself produce.
- **The blinding leaked a little.** One stylesheet comment named the skill's recipe, and I redacted it in the judge's copy. The with-skill source also carried design-intent comments (for example, the big idea stated in the CSS header), and a judge cited one as evidence. A judge reading intent from comments is not judging only the output.
- **Delivery was not a real install.** The skill was read from a file path. A real installation may behave differently.
- **One fictional brief.** Nothing here covers the other four briefs, the right-to-left case, or the conversion-focused ones.

## What this pilot changed in the tooling

- The judge prompt now warns that a with-skill report unblinds the condition.
- The report checker had missed a legitimate "Checks actually run" heading; fixed, with tests.
- `aggregate.py` now accepts a mean of several judge passes through a `judge_passes` field.
- Fixed afterwards: `check_site.py` now reports words split mid-word (`word-break-320`, `-768`, `-1440`); run on the two pilot sites it flags the baseline's email address at 320px and nothing on the with-skill site. [`blind_copy.py`](../../blind_copy.py) now strips comments from judge copies, and run on the pilot sites it removes the stylesheet comment that named a skill recipe and the design-intent comments, with identical layout, pixels and no script errors in a browser comparison.
- In this environment the file-write tool refused to let a subagent write its own report, so the runner must capture each builder's final message instead of expecting a file.

## To turn this into a result

Run at least three builds per condition on all five briefs, score with a different judge model or a human, strip design-intent comments from judge copies, and install the skill the way a user would.
