# Plan B: the same batch after three fixes

**This repeats [Plan A](../plan-a/README.md) after changing the skill to remove what Plan A found, and it measures similarity between builds, not quality.** No judge scored these sites. Same briefs, same model, same runner, same three builds per cell; only the skill changed.

## What changed in the skill

Plan A found three problems. Plan B ran with a fix for each:

1. **The dealer handed the same fonts to the same tones.** "Craft" was carried by one eligible pairing and "warm" by three, and a matching pairing was weighted up to 144 times a non-match. The fix:
   - **Pool:** 21 more verified pairings, so every tone now has at least five.
   - **Weight:** a match is now about three times likelier, so no pairing gets more than 9% of the deals under any tone.
2. **The sticky split was dealt in every direction for the default sections.** Stories and features each had only two patterns that need no extra assets. The fix:
   - **Patterns:** three new ones ([long read, spec table, disclosure list](../../../plugins/world-class-website-design/skills/world-class-website-design/references/composition.md#long-read-long-read)), which bring it down to about 40% of directions.
   - **Page rule:** use it at most once on a page.
3. **No builder did the reference research.** The skill let "browsing unavailable" stand in for "I chose not to". The fix: [`SKILL.md`](../../../SKILL.md) now says that web search, web fetch, a browser, or a networked shell all count, and that time or cost is not a reason to skip.

The builds installed the skill from a `git stash create` snapshot of these uncommitted changes. That snapshot is `skill_commit` in [`plan.json`](plan.json), on top of `skill_base_commit`. The skill files in this branch are identical to the snapshot. Everything else matches Plan A:
- **Model:** `claude-sonnet-5-5`, on Claude Code 2.1.332.
- **Container:** each build ran in a throwaway Docker container.
- **Cap:** $5 per build.
- **Order:** interleaved.

## Cost

| | Baseline | With skill |
| --- | --- | --- |
| Total for 9 builds | $1.53 | $2.87 |
| Mean per build (min to max) | $0.17 ($0.12 to $0.24) | $0.32 ($0.27 to $0.48) |
| Mean minutes per build | 1.2 | 4.9 |
| Builds stopped by the cap or an error | 0 | 0 |

With the research now attempted, a with-skill build cost slightly less than in Plan A ($0.36). The research these builders did was cheap because it was shallow; see below.

## Results against Plan A

| With-skill builds | Plan A | Plan B |
| --- | --- | --- |
| Besley with Geologica | 3 of 9 | 0 of 9 |
| Most repeated display font | Besley, 3 of 9, on 2 briefs | Young Serif, 4 of 9, on 2 briefs |
| Distinct display fonts across the three briefs | 6 | 5 |
| Pages with a sticky split | 7 of 9 (baseline 0 of 9) | 6 of 9 (baseline 1 of 9) |
| Reported attempting reference research | 0 of 9 | 9 of 9 |
| Ran `analyze_site.py` on a reference | 0 of 9 | 1 of 9 |
| Studio accent in the peach-to-orange band | 0 of 3 (baseline 2 of 3) | 0 of 3 (baseline 3 of 3) |
| Site checker warnings or failures | 2 of 9 (baseline 6 of 9) | 0 of 9 (baseline 5 of 9, one of them an overflow failure at 320px) |

Unchanged from Plan A:
- **Baseline fonts.** Every baseline build used system fonts.
- **Display fonts against the baseline.** No with-skill build shares its display font with a baseline build of the same brief.
- **The studio concept.** All six studio-portfolio builds are again built on the hollow oak and its rings.

## What this says

- **Removing the measured defaults worked, but convergence moved.**
  - **Fonts.** Besley with Geologica disappeared. Young Serif took its place, in 4 of 9 with-skill builds on two briefs. The builders paired it with three different text faces (Atkinson Hyperlegible twice, Host Grotesk, Instrument Sans), so this is the builder's own preference choosing within the deal, not the dealer repeating a pairing.
  - **Studio colour.** All three studio builds have a dark ground and a green accent (hue 116 to 141). Plan A's studio builds used lichen and sage greens too.
  - **The lesson.** Widening the options does not stop a model settling on its favourite among them.
- **Dealing the sticky split less did not stop builders using it.**
  - **How often.** It appears on 6 of 9 pages against 7 of 9 before, though the dealer now puts it in about 40% of directions instead of 100%.
  - **Rules ignored.** One docs build used it for four sections in a row, breaking both the new "at most once" rule and the existing "no two neighbouring sections share a pattern" rule in `SKILL.md`. Guidance alone did not change the habit.
- **Builders act on the checker.** 8 of 9 with-skill builders left `check_site.py` output in their folder, and none of their final sites has a warning or failure. Five of nine baseline sites do. Anything the checker reports gets fixed; anything only written in guidance does not reliably.
- **Research now happens, but it is shallow.**
  - **What they did.** Every builder attempted it, and 7 of 9 wrote a reference table; the other two said what they had fetched was too thin for one.
  - **Gallery pages.** Five of nine fetched gallery index pages (siteinspire, minimal.gallery) rather than real sites.
  - **Text only.** The fetch tool returned text without styles, so the builders could not see type or colour, and most said so.
  - **The teardown script.** Only one ran `analyze_site.py`, which measures a real render and was available in every container.

## Why this does not show the skill works

- **Small sample.** Three builds per cell. The movements in this table are a few builds each way.
- **Similarity is not quality.** No build was scored.
- **Concepts are invisible to the metric.** It cannot see that every studio build is about tree rings.

## What to try next

1. **Check page structure.** Add structure checks to `check_site.py`: warn when neighbouring sections share a layout, or when a page has more than one sticky split. Builders fix what the checker reports.
2. **Make research see the design.** Say that fetched text cannot show typography or colour. Ask for `analyze_site.py` on two or three real sites (not gallery index pages), and require their measured fonts and colours in the reference table.
3. **Assign a direction instead of offering three.** The seed picks the direction to build, and it may be overridden only with a written reason. That takes the model's preference out of the choice it keeps converging through.

## Files and reproduction

The layout matches Plan A:
- [`sites/`](sites/), [`reports/`](reports/), and [`site-checks/`](site-checks/): the sites, the builders' reports, and the checker results.
- [`convergence/`](convergence/convergence.md): the convergence report, its fingerprints, and downscaled annotated screenshots.
- [`costs.md`](costs.md), [`runs.json`](runs.json), [`plan.json`](plan.json), and [`manifest.json`](manifest.json).

```bash
python3 evals/convergence.py evals/pilots/plan-b/manifest.json --out evals/out/plan-b      # re-render (needs Playwright and network for fonts)
python3 evals/convergence.py --from-fingerprints evals/pilots/plan-b/convergence/fingerprints --out evals/out/plan-b
```

[`evals/test_plan_b.py`](../../test_plan_b.py) checks the facts on this page against the recorded data.
