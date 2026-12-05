# Plan A: convergence across three briefs, three runs per condition

**This measures how alike the builds are, not whether they are good.** No judge scored these sites. It answers one question from the [divergence guidance](../../../plugins/world-class-website-design/skills/world-class-website-design/references/divergence.md): do builds made with the skill still land on the fonts, accent, and page structure that baseline builds converge on? It is three builds per cell on one model, so it is a first measurement, not a verdict.

## What was run

- **Briefs:** [`studio-portfolio`](../../briefs/studio-portfolio.md), [`local-business`](../../briefs/local-business.md), and [`docs-product`](../../briefs/docs-product.md), chosen for unlike tones: a design studio, a bakery, and developer documentation.
- **Builds:** 3 per brief and condition, 18 in all, run on 2026-12-01 with [`run_builds.py`](../../run_builds.py) in Docker mode, as committed in 05ab15b. The settings are in [`plan.json`](plan.json).
  - **Model:** `claude-sonnet-5-5` for both conditions, on Claude Code 2.1.332.
  - **Prompt:** identical apart from the first sentence, `Use the world-class-website-design skill.`
  - **Cap:** $5 per build.
  - **Order:** shuffled, so the conditions interleaved.
- **Isolation:** each build ran in its own throwaway container ([`evals/docker/Dockerfile`](../../docker/Dockerfile)). The container held an empty folder, Python with Playwright and Chromium, Node, internet access, and an unrestricted shell. No denied commands were possible, so none were recorded.
  - **The skill:** for with-skill builds it was installed at `.claude/skills/` from commit `5f8854d`, without the rubric, briefs, judge prompt, or pilot.
  - **Uncommitted changes:** `plan.json` records that the repository had them when the batch was prepared. They were runner changes only; the installed skill is that commit.
- **Measurement:** [`check_site.py`](../../../plugins/world-class-website-design/skills/world-class-website-design/scripts/check_site.py) on every site, then [`convergence.py`](../../convergence.py) on all 18. I checked the convergence classifier's section tokens against the annotated screenshots for three builds (two with-skill, one baseline), and they matched what the pages show.
- **Kept here:**
  - [`sites/`](sites/): the 18 sites as built.
  - [`reports/`](reports/): each builder's final message.
  - [`site-checks/`](site-checks/): the checker results, with the local `target` path removed.
  - [`convergence/`](convergence/convergence.md): the convergence report, fingerprints, and downscaled annotated screenshots.
  - [`costs.md`](costs.md) and [`runs.json`](runs.json): cost, time, and tokens.
  - [`manifest.json`](manifest.json): the manifest that re-runs the measurement on the recorded sites.

An earlier smoke test, run on the host without Docker, is not counted: Windows builders reached for PowerShell and compound commands, the allow-list denied nearly all of them, and neither builder could run a check. That is why Docker mode exists.

## Cost

| | Baseline | With skill |
| --- | --- | --- |
| Total for 9 builds | $1.48 | $3.24 |
| Mean per build (min to max) | $0.16 ($0.13 to $0.21) | $0.36 ($0.25 to $0.60) |
| Mean minutes per build | 1.2 | 5.3 |
| Builds stopped by the cap or an error | 0 | 0 |

Costs are what Claude Code reported at API prices. The skill roughly doubles the cost and quadruples the time, as in the pilot. The studio portfolio is the most expensive brief with the skill (mean $0.51, 7.9 minutes).

## Results

### What moved

- **Fonts.**
  - **Baseline:** every build used a system font stack, with no web fonts: Georgia, Iowan Old Style, `system-ui`, and `ui-monospace`.
  - **With skill:** 7 of 9 builds used Google Fonts families from the dealer's pool, 4 of them as a dealt pair and 3 combining faces from different pairs. The other 2 (both docs) used a system serif stack.
  - **Across conditions:** no with-skill build shares its display font with any baseline build of the same brief. Across briefs, the with-skill builds used 6 display fonts and the baseline builds 4.
- **Page structure.** The section-order distance from with-skill builds to the baseline builds of the same brief is 0.66 to 0.78 (0 is identical structure, 1 is nothing in common). Within each condition it is 0.43 to 0.76.
- **Accent, on the studio portfolio.** 2 of 3 baseline builds put the accent in the peach-to-orange band generated sites default to. No with-skill build did.
- **Site checker.**
  - **Baseline:** 6 of 9 builds had a warning or failure. That includes one contrast failure (3.68:1 on a year label) and an email address split mid-word at 320px, the flaw the pilot found. The others were controls under 24px on a phone and content hidden without JavaScript.
  - **With skill:** 2 of 9 builds had a warning, both because about 11% of the text is hidden until scripts run.
  - **Why:** with-skill builders run the checker themselves; 8 of 9 left its output in their folder.

### Where the skill made new defaults

- **One font pair recurs.** Besley with Geologica appears in 3 of 9 with-skill builds, on two different briefs. The dealer causes this. Dealing 60 seeds of three directions each, with the dealer at commit `5f8854d`, gives:

  | Tone passed to `diverge.py` | Directions with Besley and Geologica |
  | --- | --- |
  | none | 6% |
  | `warm,friendly` | 21% |

  Filtering by tone narrows the 23 eligible pairs to a handful, so the dealer converges within its own pool.
- **Sticky split sections.** A heading held on the left while content scrolls on the right (`section:split-sticky`) appears in **7 of 9 with-skill builds and 0 of 9 baseline builds**. It is the skill's most consistent structural signature, and it is the opposite of divergence.
- **The bakery is ember red in both conditions.** All six bakery builds have an accent at a hue of 33 to 51 degrees, inside the peach-to-orange band that the dealer avoids. The with-skill builders say they rejected terracotta and the dealt palettes, then chose "ember red". The name Salt & Ember fairly suggests that colour, so this may be the right choice rather than a default. The metric cannot tell the two apart.

### What converged that the metric cannot see

- **The concept.** All six studio-portfolio builds, in both conditions, are built on the same motif from the studio's name: a hollow oak, its growth rings, its trunk or bark. The pilot found the same. Fonts and colours moved; the idea did not.

### What the skill asks for that did not happen

- **Reference research: 0 of 9.** Every with-skill builder reports that it inspected no reference sites and produced no reference-comparison table, though web search and fetch were available in the container. The skill's research step was skipped on every build.
- **The dealer.** 8 of 9 with-skill reports mention `diverge.py`. This is taken from the reports and cannot be confirmed: the builds kept no session logs.

## Why this does not show the skill works

- **Three builds per cell, one model.** Differences between cells of three can be luck. The fact most likely to hold is the one that is large and consistent: the sticky split in 7 of 9 against 0 of 9.
- **Similarity is not quality.** No build was scored. Builds can differ from the baseline and be worse.
- **The baseline here is not the pilot's baseline.** The pilot's baseline used Fraunces; these used system fonts. The model, Claude Code version, or delivery differ, so this batch does not reproduce the pilot's specific convergence.
- **Concept-level convergence is invisible to the metric.** It reads fonts, colour, and layout geometry.

## Reproduce the measurement

```bash
python3 evals/convergence.py evals/pilots/plan-a/manifest.json --out evals/out/plan-a      # re-render the recorded sites (needs Playwright)
python3 evals/convergence.py --from-fingerprints evals/pilots/plan-a/convergence/fingerprints --out evals/out/plan-a   # re-analyse, offline
```

Re-rendering loads the sites' Google Fonts, so it needs network access to match exactly. [`evals/test_plan_a.py`](../../test_plan_a.py) re-analyses the recorded fingerprints and checks the facts this page states.

## What this changed

- **The runner.** Builds now run in Docker, and builders start without the launching session's environment variables.
- **The convergence metric.** It now labels common operating-system fonts such as Iowan Old Style as system fonts. It had reported them as "other", which made a system stack look like a deliberate choice.
- **Next to fix in the skill:**
  - the dealer's tone filter, which makes it converge within its own pool;
  - how often the sticky split gets dealt or chosen;
  - the research step, which no builder performed.
