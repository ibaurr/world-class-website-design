# Evals

This is how to find out whether the skill makes the generated websites better, instead of assuming it does. It compares a **baseline** agent (no skill) with a **with-skill** agent on the same fixed briefs, scores the results with one rubric, and reports the difference without hiding blockers.

One single-run pilot has been done ([`pilots/studio-portfolio`](pilots/studio-portfolio/README.md)). It tested the process and is **not evidence** that the skill works: one build per condition on one brief, scored by the same kind of model that built the sites.

A first measured batch has also been run: [Plan A](pilots/plan-a/README.md), 18 builds across three briefs, measured for convergence without a judge. With the skill, builds left the baseline's fonts and page structure. They also converged on new defaults of their own: one dealt font pair and a sticky split layout. No builder did the skill's reference research. [Plan B](pilots/plan-b/README.md) repeated it after fixing those three things. The fixed defaults went away, but convergence moved to new ones (Young Serif, a dark ground with a green accent on the studio brief), the sticky split stayed on 6 of 9 pages, and research was attempted everywhere but stayed shallow. [Plan C](pilots/plan-c/README.md) fixed those in turn: the dealer assigns the direction, the site checker warns about page structure, and research must measure real sites. With-skill builds then used 8 display fonts in 9 builds, the sticky split fell to 3 of 9 pages, and 7 of 9 builders kept measurements of real sites. Those 18 sites were then scored blind with a model judge: with-skill builds scored 8.8 points higher on 100, clearly on two briefs and barely on the third (see the Plan C page for what that does not show).

## What is here

| Part | What it does |
| --- | --- |
| [`briefs/`](briefs/) | Five fixed briefs with the facts the site may use and what it must not invent: SaaS landing, studio portfolio, local business, developer docs, and a bilingual Arabic and English nonprofit. |
| [`rubric.md`](rubric.md) | Scoring rubric. Weights follow the Awwwards evaluation page (Design 40, Usability 30, Creativity 20, Content 10); the sub-criteria are this repository's own interpretation. |
| [`check_site.py`](../plugins/world-class-website-design/skills/world-class-website-design/scripts/check_site.py) | Measures a generated site: overflow and words split mid-word at 320, 768 and 1440, semantics, computed contrast, keyboard focus, content without JavaScript, reduced motion, link validity, weight, and page structure (neighbouring sections with one layout, more than one sticky split). Saves screenshots. |
| [`check_report.py`](../plugins/world-class-website-design/skills/world-class-website-design/scripts/check_report.py) | Checks the agent's final report for the skill's required parts and for overclaiming, and warns when the reference table cites gallery pages instead of sites or no reference was measured with `analyze_site.py`. With `--project`, it also compares the report's seeds with the dealer's draw log (`deals.jsonl`) and a claim to have measured with the `teardown.md` files kept in the project. |
| [`judge-prompt.md`](judge-prompt.md) | Instructions for a model or human judge. |
| [`blind_copy.py`](blind_copy.py) | Builds the blinded copies a judge sees: anonymous shuffled folders, comments stripped from the source, `target` removed from `site-check.json`, the brief's Prompt section removed, a leak scan, and the answer key kept outside the judged folder. |
| [`run_judges.py`](run_judges.py) | Runs the judge prompt on each blinded site, several passes each, in read-only containers, then unblinds and averages them into result files. |
| [`aggregate.py`](aggregate.py) | Combines scored runs into a baseline-versus-skill table. |
| [`run_builds.py`](run_builds.py) | Runs the builds headless with `claude -p`, each in a throwaway Docker container built from [`docker/Dockerfile`](docker/Dockerfile) (or on this machine): one isolated folder per run, the skill installed from a git commit for with-skill runs, the same prompt apart from its first sentence, a spending cap per run, and an interleaved order. Records each build's cost, time, tokens, and denied commands, and writes the manifests the other tools take. See [Running the builds](#running-the-builds). |
| [`convergence.py`](convergence.py) | Measures how much a set of built sites resemble each other, with no judge: fonts, accent colour, ground, and the order and layout of sections, within each brief and condition, against the baseline, and across briefs. Saves annotated screenshots so its classification can be checked by eye. |
| [`fixtures/`](fixtures/) | Small sites used to test the tooling: one clean, one broken in every way the checker detects, two for the hard contrast cases, one for words split mid-word, and one full of tricky comments for the stripper. |

## How to run an evaluation

1. **Pick the cells.** Each brief in each of two conditions, with at least **3 runs per cell**. Fewer than 3 and the aggregate report marks the cell as anecdotal.
2. **Keep the conditions identical except for the skill.**
   - Same model and version, same settings, same brief text.
   - With-skill: the skill is installed in the project (see the main README) and the prompt starts with `Use the world-class-website-design skill.`
   - Baseline: no skill installed and no mention of it. The rest of the prompt is identical.
   - Start every run from an empty folder, and record the skill's commit hash.
   [`run_builds.py`](run_builds.py) does steps 2 and 3 for you; see [Running the builds](#running-the-builds).
3. **Collect the output.** For each run, keep the `site/` folder and the agent's final response.
4. **Measure it.**
   ```bash
   pip install playwright && python3 -m playwright install chromium
   python3 plugins/world-class-website-design/skills/world-class-website-design/scripts/check_site.py runs/saas-landing/baseline-1/site --out evals/out/saas-landing/baseline-1
   python3 plugins/world-class-website-design/skills/world-class-website-design/scripts/check_report.py runs/saas-landing/baseline-1/report.md --project runs/saas-landing/baseline-1/work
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
   Give each judge one `site-NN` folder and [`judge-prompt.md`](judge-prompt.md). Score each site at least twice with a model judge, or use a human for the final numbers. [`run_judges.py`](run_judges.py) does this headless: put each brief's blinded folder and its key side by side (`ROOT/<brief>/site-NN/`, `ROOT/<brief>.key.json`), and it runs every pass in a throwaway container that sees one site folder, read-only, with file reading as its only tool. `collect` opens the keys, averages the passes, and writes the result files for step 6:
   ```bash
   python3 evals/run_judges.py run ROOT --env-file ../token.env --passes 2 --jobs 3      # --dry-run first; --limit 1 to price one pass
   python3 evals/run_judges.py collect ROOT --out evals/results
   ```
   The judge model defaults to `claude-opus-5-5`, not the builders' model, so no site is scored by the model that built it.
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

## Running the builds

[`run_builds.py`](run_builds.py) runs Claude Code headless in each run folder and keeps everything else the same. Its defaults are the smallest run the convergence metric does not call anecdotal: three briefs with unlike tones (`studio-portfolio`, `local-business`, `docs-product`), three runs of each, in two conditions, so eighteen builds.

Run the builds in Docker. Each build gets a throwaway Linux container that sees only its own `work/` folder. The container has an unrestricted shell, Python with Playwright and Chromium (so the skill's checker runs), Node, and internet access. None of your files and none of your `~/.claude` setup reach it.

```bash
docker build -t wcwd-builder --build-arg CLAUDE_CODE_VERSION=2.1.332 evals/docker   # match `claude --version`
claude setup-token        # in your own terminal; save the token as one line, CLAUDE_CODE_OAUTH_TOKEN=..., in a file
                          # outside this repository (or use ANTHROPIC_API_KEY=... to bill an API key instead)
python3 evals/run_builds.py prepare ../wcwd-runs/plan-a --docker wcwd-builder      # spends nothing; prints the most it could spend
python3 evals/run_builds.py run ../wcwd-runs/plan-a --env-file ../wcwd-runs/token.env --dry-run
python3 evals/run_builds.py run ../wcwd-runs/plan-a --env-file ../wcwd-runs/token.env --limit 2   # smoke test: one build of each condition
python3 evals/run_builds.py collect ../wcwd-runs/plan-a              # read costs.md and both report.md files before going on
python3 evals/run_builds.py run ../wcwd-runs/plan-a --env-file ../wcwd-runs/token.env --jobs 3   # the rest; finished runs are skipped
python3 evals/run_builds.py collect ../wcwd-runs/plan-a --check-sites
python3 evals/convergence.py ../wcwd-runs/plan-a/manifest.json --out ../wcwd-runs/plan-a/convergence
```

**What it holds equal.**
- **Prompt.** Both conditions get the brief's prompt followed by the brief itself, without its Prompt section. With-skill runs add `Use the world-class-website-design skill.` in front; the tests check that nothing else differs.
- **Model and cap.** The same model (default `claude-sonnet-5-5`, the pilot's) and the same spending cap per run, `--max-budget-usd` (default $5).
- **Order.** Run order is shuffled within rounds, so the conditions interleave and any drift during the batch falls on both.
- **Tools.** In Docker, both conditions get the same image and an unrestricted shell inside it. Without Docker, both get the same allow-list, and anything else is denied and counted in `costs.md`.
- **Settings.** No MCP servers in either condition. Without Docker, your user settings file is also switched off.
- **Environment.** Builders start with no Claude Code session variables from whatever launched the runner. A runner started from inside a Claude Code session would otherwise pass that session's variables to every builder, including its effort setting (`CLAUDE_EFFORT`) and session identity. `PWD` is set to the builder's own folder as a precaution. In Docker the container's environment is separate anyway; only the login from `--env-file` is passed in.

**What it isolates.**
- **The builder's folder.** Each builder works in an empty `work/` folder, and the prompt, results, and notes live beside it. In Docker that folder is all the builder can see.
- **The skill copy.** For with-skill runs, the skill is installed at `work/.claude/skills/world-class-website-design/`, the way the main README's installation does it. It comes from a git commit, recorded in `plan.json` (uncommitted changes are not included). The copy leaves out `evals/` except `check_site.py`, so the builder cannot read the rubric, the briefs, the judge prompt, or the pilot's sites. The skill's links to the pilot are dead in that copy.
- **The batch folder.** `prepare` refuses a batch folder inside this repository. Without Docker, it also refuses one with a `CLAUDE.md`, `AGENTS.md`, or project skills in any folder above it.

**Without Docker** (omit `--docker`; `run` then needs `claude` on PATH and no `--env-file`), three things are not controlled:
- **Your user-level setup.** Your `~/.claude/CLAUDE.md`, user skills, and plugins reach both conditions. That is fair between them, but it is not a clean machine.
- **Python for the with-skill builder.** The skill tells it to run its `scripts/check_site.py`, so it needs a `python3` with Playwright on PATH. `prepare` warns if there is none.
- **Windows shells.** The allowed commands are written as Bash prefix rules. The first smoke test, on Windows, had nearly every command denied: builders reached for PowerShell and compound commands. Neither build could run a check, so neither was a fair test.

**What it cannot control.**
- **The cost figure.** It is what Claude Code reports at API prices (`total_cost_usd`). On a subscription the real cost is usage limits. Fields the output does not contain show as blank, so check the smoke test's `costs.md` before running the rest.
- **The cap.** A build stopped by the cap, or by the time limit (`--timeout-min`, default 60), is marked unfinished and left out of the manifests. Re-run it or count it as a failure. Dropping it quietly favours whichever condition failed more.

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
- **What it cannot separate.** Patterns with the same geometry get the same token, so they are indistinguishable to it: a plain form, a timeline, an index list, a spec table and a disclosure list are all compact stacked rows; ruled columns and big numbers are both three across; a type hero and a statement hero are both a large headline; a sentence form, a pull statement and a long read are all one stacked column; a margin-notes layout and a two-column layout are both a split. About eleven kinds of section are told apart, out of twenty-three patterns. Two sites can share a token sequence and look unlike each other.
- **Other limits.** Fonts are the names the CSS declares, not what finally rendered. The accent is usually, not always, the colour the designer meant. Phone widths are not meaningful, because layouts stack there. Content that appears only after interaction is not seen. With fewer than three builds in a cell the numbers are marked anecdotal.
- **How to read it.** Compare conditions on the same briefs. The question it answers is whether the with-skill builds still land where the baseline builds land (the matches in the "Against the baseline" table), and whether one font keeps turning up across unrelated briefs.

## Tests

```bash
python3 -m unittest evals.test_evals               # offline: report, aggregation, checker logic
python3 -m unittest evals.test_check_site          # needs Playwright: runs the checker on the fixtures
python3 -m unittest evals.test_convergence         # metrics offline; fingerprints, pattern table, and pilot sites need Playwright
python3 -m unittest evals.test_run_builds          # offline, needs git; runs against a fake claude, so nothing is billed
python3 -m unittest evals.test_plan_a              # offline: the facts the Plan A page states, checked against its recorded data
python3 -m unittest evals.test_plan_b              # offline: the same for Plan B
python3 -m unittest evals.test_plan_c              # offline: the same for Plan C
```

The fixture tests assert that the clean site produces no failure, that every defect planted in the broken site is detected, and that the hard contrast cases (a scroll-driven fade, a pseudo-element button fill, text over a backdrop) are neither falsely failed nor allowed to hide a genuinely failing element.
