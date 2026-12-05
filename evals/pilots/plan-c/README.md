# Plan C: the same batch after Plan B's three fixes

**This repeats [Plan B](../plan-b/README.md) after changing the skill to remove what Plan B found, and it measures similarity between builds, then quality.** The sites were scored afterwards by a blind model judge ([Quality, scored blind](#quality-scored-blind)). Same briefs, same model, same runner, same Docker image, and three builds per cell; only the skill changed.

## What changed in the skill

Plan B found three problems. Plan C ran with a fix for each:

1. **Builders chose by taste among the dealt directions.** Young Serif came back in 4 of 9 builds, paired with three different text faces. The fix: [`diverge.py`](../../../plugins/world-class-website-design/skills/world-class-website-design/scripts/diverge.py) still deals three directions, but the seed now assigns the one to build. The builder may override it, whole or one axis, only with a written reason from the brief, and takes the replacement from the next direction in order.
2. **Guidance alone did not stop the sticky split.** It was on 6 of 9 pages, one of them with four in a row. The fix: [`check_site.py`](../../../plugins/world-class-website-design/skills/world-class-website-design/scripts/check_site.py) now warns when neighbouring sections share a layout or when a page has more than one sticky split, naming the sections by heading. Plan B showed that builders fix what the checker reports.
3. **Research was shallow.** Builders fetched text, cited gallery pages, and only one measured a site. The fix: [`SKILL.md`](../../../SKILL.md) now says a gallery page is not a reference and fetched text cannot show type or colour. It asks for `analyze_site.py` on two or three real sites, and for their measured fonts and colours in the table.

The builds installed the skill from commit `643dd41` (`skill_commit` in [`plan.json`](plan.json)), with no uncommitted changes. Everything else matches Plans A and B:
- **Model:** `claude-sonnet-5-5`, on Claude Code 2.1.332.
- **Container:** each build ran in a throwaway Docker container, from the same image as Plan B.
- **Cap:** $5 per build.
- **Order:** interleaved, three builds at a time.

## Cost

| | Baseline | With skill |
| --- | --- | --- |
| Total for 9 builds | $1.57 | $3.83 |
| Mean per build (min to max) | $0.17 ($0.13 to $0.25) | $0.43 ($0.23 to $0.62) |
| Mean minutes per build | 1.3 | 6.9 |
| Builds stopped by the cap or an error | 0 | 0 |

A with-skill build cost $0.11 more than in Plan B ($0.32), and took two minutes longer. That is the price of rendering and measuring real reference sites.

## Results against Plans A and B

| With-skill builds | Plan A | Plan B | Plan C |
| --- | --- | --- | --- |
| Distinct display fonts | 6 | 5 | 8 |
| Most repeated display font | Besley, 3 of 9 | Young Serif, 4 of 9 | Gelasio, 2 of 9 |
| Pages with a sticky split | 7 of 9 | 6 of 9 | 3 of 9, none with more than one |
| Accent in a default hue band | 4 of 9 | 2 of 9 | 1 of 9 |
| Ran `analyze_site.py` on real sites | 0 of 9 | 1 of 9 | 9 of 9 by their reports, 7 with the output kept |
| Reference table cites a gallery page | no tables | 3 of 9 | 1 of 9 |
| Final site with a checker warning or failure | 2 of 9 | 0 of 9 | 2 of 9, both a structure warning |

Plans A and B were checked before the structure check existed, so their checker row cannot count structure warnings.

The baseline did not stay still. Its builds used 5 display fonts against 2 in Plan B, one of them Fraunces, and every baseline build still had a light ground. With three builds per cell, a difference of one or two builds is within what the baseline itself varies by.

## What this says

- **Assigning the direction worked on type.**
  - **No font took over.** Eight display faces in nine builds. Gelasio appeared twice, both times with Rethink Sans: the same dealt pairing, assigned by two different seeds, not a builder's preference.
  - **Builders followed the assignment.** Six of nine built the assigned direction unchanged. Two overrode part of it with a reason from the brief: one replaced a monospace face and a cool ground because the brief asks for warm and playful, and took both from the next direction as the rule says; the other changed two layouts for clarity. One dealt again because the first deal's "futuristic, technical" face contradicted the brief's quiet voice.
  - **Studio colour moved.** Plan B's three studio builds all had a dark ground and a green accent. Plan C's have accents at hues 236.5, 3.2, and 155.5, and two of the three grounds are light.
- **The checker changed the structure, guidance had not.**
  - **The sticky split.** It is on 3 of 9 pages, each once. In Plan B it was on 6 of 9, once four times on one page.
  - **The warnings left in place.** Two final sites still have a neighbouring-layout warning. Both builders saw it: one disclosed it after trying a two-column layout, and the other argued that its disclosure list and ruled list differ, which is the documented limit of a check that measures layout, not pattern. Four of nine baseline sites have the same warning.
- **Research now measures real sites.**
  - **Measured.** Seven of nine builders kept `analyze_site.py` output for real sites, two or three each ([`research.json`](research.json)). The other two say they measured. One wrote its output to `/tmp`, where it was not kept. The other's output is nowhere in its folder, so that claim cannot be checked.
  - **In the tables.** Measured fonts and colours now appear as evidence, for example "Fonts: Sprig (display) and BasisGrotesque. Colours: `#121212`, `#f5f5ed`, `#cf2030`".
  - **Galleries.** One table cites a gallery page, against three in Plan B.
- **The studio concept did not move, and probably should not.** All six studio builds, baseline and with skill, build on the hollow oak and its rings. The studio in the brief is called Hollow Oak, so this is a concept the brief hands every builder, not a default the skill can remove.

## Quality, scored blind

After the convergence analysis, all 18 sites were scored against the [rubric](../../rubric.md) with [`run_judges.py`](../../run_judges.py).
- **Blinding.** [`blind_copy.py`](../../blind_copy.py) made the judge's copies, and its leak scan found nothing.
- **The judge.** `claude-opus-5-5`, not the builders' model, ran twice on each site. Each pass ran in a container that could read one site's folder and nothing else.
- **What the judge saw.** The brief, the rubric, the screenshots, the checker's results, and the source. It did not see the builder's report, which would give the condition away, so false test claims were not judged.
- **Cost.** 36 passes cost $8.93, about 30 seconds each.

| Brief | Baseline, mean (min to max) | With skill, mean (min to max) | Difference |
| --- | --- | --- | --- |
| docs-product | 54.6 (53.1 to 55.6) | 65.0 (65.0 to 65.0) | +10.4 |
| local-business | 55.4 (54.4 to 56.9) | 69.6 (65.0 to 76.9) | +14.2 |
| studio-portfolio | 72.1 (71.2 to 73.1) | 74.0 (71.9 to 76.9) | +1.9 |

Scores are 0 to 100, weighted as the rubric says. Each cell holds three builds, and each build's score is the mean of two passes. [`scores.md`](scores/scores.md) has the full aggregate, [`judge-passes.json`](scores/judge-passes.json) every pass with its reasons, and [`keys/`](scores/keys/) the answer keys.

| Criterion (0 to 4) | Weight | Baseline | With skill |
| --- | --- | --- | --- |
| Design | 40% | 2.28 | 2.69 |
| Usability | 30% | 2.86 | 3.11 |
| Creativity | 20% | 1.86 | 2.33 |
| Content | 10% | 2.86 | 3.03 |

What it says:
- **Two of the three briefs moved clearly.** On docs-product and local-business, every with-skill build outscored every baseline build. For the baselines, the judge's reasons describe the rubric's "competent but generic": system fonts, no web fonts loaded, and one centred column. For the with-skill builds, they call the type and colour choices deliberate. Even so, most of their Creativity reasons still call the page sequence a familiar pattern, and Creativity is the lowest criterion in both conditions.
- **The studio brief barely moved.** Its baseline already scored 72, with Creativity at 3.0 in every build. The brief names the studio Hollow Oak, and every builder, with the skill or without, built on the oak. A brief that hands every builder its concept leaves the skill little to add.
- **No blockers in either condition.** One pass of one build counted an invented claim: a lede that says "every apply can be undone", where the brief says undo reverses the last apply. The other pass of the same build did not count it.
- **The two passes agreed.** 57 of 72 criterion scores were identical between passes, and none differed by more than 0.5.

What it does not say:
- **One judge, and no human.** Agreement between two passes of one model is consistency, not validity. A spot check by eye (docs-product, baseline 3 against with-skill 1) agrees with the order, but nobody has checked the scores themselves.
- **More time, or the method?** A with-skill build ran 6.9 minutes against 1.3 and cost $0.43 against $0.17. This cannot separate the skill's method from the extra work it makes the builder do.
- **Stills only.** The judge saw still screenshots, so motion is judged from the source and marked unverified.
- **Small sample.** Three builds per cell. On docs-product and local-business the two conditions do not overlap. On studio-portfolio they do.

## Why this does not show the skill works

- **Small sample.** Three builds per cell. The baseline moved between batches by as much as some of these differences.
- **Similarity is not quality.** The convergence numbers show the with-skill builds are less alike, not that they are better. The blind scores above are the evidence for better, from one model judge.
- **Claims are not checked.** Builders report what they measured and why they overrode; only the teardown folders were checked against those claims.
- **Seeds.** Two builders passed their own seeds (5502 and 41) instead of letting the dealer pick one. The dealer allows that. Nothing in these reports suggests a builder tried seeds until it liked the result, but nothing would show it if one had.

## What to try next

1. **Score quality.** Done after this page was first written; see [Quality, scored blind](#quality-scored-blind). A human check of a sample of the scores is still to do.
2. **Take the seed out of the builder's hands.** Done since: [`diverge.py`](../../../plugins/world-class-website-design/skills/world-class-website-design/scripts/diverge.py) refuses a seed the builder chooses unless it repeats a logged draw, and appends every draw to `deals.jsonl` in the project.
3. **Keep the evidence.** Done since: the skill asks for teardowns in the project folder, and `check_report.py --project` compares a report's seeds and measurement claims with the files kept. Run on this batch, it flags the same two builds that [`research.json`](research.json) lists without teardowns.
4. **Separate the method from the effort.** A baseline told to take as long, research, and check its work would show how much of the score difference is the skill's method.

## Files and reproduction

The layout matches Plans A and B:
- [`sites/`](sites/), [`reports/`](reports/), and [`site-checks/`](site-checks/): the sites, the builders' reports, and the checker results.
- [`convergence/`](convergence/convergence.md): the convergence report, its fingerprints, and downscaled annotated screenshots.
- [`scores/`](scores/): the blind judge's results, one file per build, every pass with its reasons, the answer keys, and the aggregate.
- [`research.json`](research.json): which with-skill builds kept teardowns, by folder name. The teardowns measure third-party sites, so they are not copied here.
- [`costs.md`](costs.md), [`runs.json`](runs.json), [`plan.json`](plan.json), and [`manifest.json`](manifest.json).

```bash
python3 evals/convergence.py evals/pilots/plan-c/manifest.json --out evals/out/plan-c      # re-render (needs Playwright and network for fonts)
python3 evals/convergence.py --from-fingerprints evals/pilots/plan-c/convergence/fingerprints --out evals/out/plan-c
```

[`evals/test_plan_c.py`](../../test_plan_c.py) checks the facts on this page against the recorded data.
