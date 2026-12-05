# Diverging from the defaults

Use this in [creative direction](creative-ambition.md), before the brief is written. It exists because a model told to "be original" tends to give the same answer with a fresh justification, and because this skill's own starter list was probably making that worse.

## What the evidence shows, and how little it proves

In this repository's [pilot](https://github.com/ibaurr/world-class-website-design/blob/main/evals/pilots/studio-portfolio/README.md), two independent builds of one brief, one with the skill and one without, converged:

- **Type.** Both set the site in Fraunces and Instrument Sans, and both added Caveat for handwritten notes. Against the 1,961 families in the Google Fonts catalogue, their popularity ranks are Fraunces 61, Caveat 83, and Instrument Sans 86 (Google Fonts metadata, read on 2026-12-01). They are not the most popular families. They are the fashionable tier just below, which is where builds tend to land when told to avoid the obvious.
- **Colour.** Both used a warm cream or dark ground with a peach accent (`#f0a070` and `#e8946a`, read from the two stylesheets).
- **Composition.** Both built the same sequence: hero, work, studio, contact, footer. Judges called the layout below the hero conventional in both.
- **The skill's own list.** The "Starting points" table in [art direction](art-direction.md) recommended Fraunces, Instrument Serif, and Geist. Two of the three families both builds chose were on it. A short closed list can only reinforce a default, so it has been demoted and this method added.

This is one brief and two builds. It shows that the pattern exists. It does not show how strong or how general it is, and it does not show that anything below fixes it. The evaluation in [`evals/`](https://github.com/ibaurr/world-class-website-design/blob/main/evals/README.md) is how that gets measured.

## The method

1. **Write down the obvious answer first.** Before looking at anything, note what you would reach for on each axis: the concept, the display face, the text face, the palette, the hero, and the section sequence. This is the thing to beat. If you skip this step you cannot tell later whether you chose or defaulted.
2. **Deal directions, and take the one assigned.** Your own habits cannot produce a draw outside your habits, so take it from outside:

   ```bash
   python3 <skill>/scripts/diverge.py --tone calm,literary --sections list,narrative,facts,cta,footer
   ```

   Run it from the project folder and do not pass `--seed`. The dealer picks the seed and appends every draw to `deals.jsonl` there; `--seed` is refused unless it repeats a draw already in that log. In [Plan C](https://github.com/ibaurr/world-class-website-design/blob/main/evals/pilots/plan-c/README.md) two builders passed seeds of their own, and nothing showed whether they had tried others first.

   It deals three directions from a pool of hand-picked pairings verified against Google Fonts, from palettes computed with the contrast floors enforced, and from the [composition patterns](composition.md). Tell it the tones you want, the kinds of sections the page has, the scripts it must set (`--scripts latin,arabic`), and which optional assets the project really has (`--has images,notes,two-sides,object`). A pattern that needs an asset you do not have is never dealt. Without Python, write three directions by hand that differ in type category, light or dark ground, accent hue family, and hero composition, and avoid the families in the common tier. Then build the first one you wrote, before comparing them, so the choice is not made by taste.
3. **Build the assigned direction.** The seed assigns one of the three, and the output says which. Design with its type, colour, and composition as constraints: they are a starting point you make fit the concept, not a finished design. Choosing among three by fit sounds right, but in [Plan B](https://github.com/ibaurr/world-class-website-design/blob/main/evals/pilots/plan-b/README.md) it let the model's taste choose again: one display face came back in 4 of 9 builds, paired with three different text faces.
   - **Overriding.** Replace the whole direction, or one axis of it (type, colour, or composition), only when it fails something the brief states: the content, the audience, the scripts, or accessibility. Write that reason in the brief. "I prefer", "it fits the mood better", or "it feels more premium" are not reasons. Take the replacement from the next direction in order (after C, A), not from the one you like best.
   - **Dealing again.** Deal again only for a reason of the same kind, such as tones that did not describe the brief, and record every seed: report every draw in `deals.jsonl`, not only the one you built. Dealing again until the obvious answer returns is not allowed, and the log shows it.
4. **Beat the default, or earn it.** Compare the result with the obvious answer from step 1. If they match, say what the concept gains from it. If you cannot, choose again.
5. **Verify what the dealer cannot.**
   - Glyph coverage for the real text, including accents, numerals, and every script on the site.
   - The font's license on its own page, and a loading plan from [typography](typography.md).
   - Contrast on the real combinations in use. The dealer guarantees the palette's role pairs; it knows nothing about your text over an image or a gradient.
   - That the composition suits the real content. A pattern is a structure, not a reason.
6. **Record it.** Put every seed in `deals.jsonl`, the directions dealt, the assigned direction, any override with its reason, and the obvious default in the [brief](templates/brief.md), and repeat them in the final report. Keep `deals.jsonl` in the project, out of what you deploy: `python3 <skill>/scripts/check_report.py report.md --project <folder>` compares the report's seeds with it.

## What the dealer guarantees, and what it does not

It guarantees, in code and under test:

- Every family named exists in Google Fonts and has a known license directory, and a pairing that claims Arabic covers Arabic.
- Ink on the ground is at least 12:1, muted ink and the accent are at least 4.5:1, and strong lines are at least 3:1, with the numbers shown for each palette.
- The default hue bands (peach and orange, indigo and violet) and the most popular hundred families are left out unless you pass `--allow-common`.
- The three directions differ in display face, accent hue family, mode and ground, and hero.
- The assigned direction comes from the seed, each direction equally likely, and drawing it does not change what a seed deals.
- The seed is random unless it repeats a draw already in the log, and every draw is appended to the log, refused ones excepted.
- No two neighbouring sections share a pattern, and no pattern is dealt for an asset you said you lack.

It does not guarantee that a direction is tasteful, that it fits your brand, or that it is better than the default. Unusual is not the same as good. A direction is good only if it serves the audience and the content and still meets the accessibility floor.

## Limits

- The pool is a small, hand-picked set. It widens the draw. It does not make the result unbounded, and the tone tags are this repository's judgement, to be tested in a brief and not facts about the fonts.
- Popularity ranks drift. Run `python3 <skill>/scripts/refresh_font_pool.py --check` to see whether the pool still matches Google Fonts, and without `--check` to rewrite it.
- Popularity is a proxy for what builds converge on, not a measurement of it. The pilot is the evidence, and it is small.
- It has not yet been measured whether this raises the Creativity score. Treat it as a hypothesis. [`evals/convergence.py`](https://github.com/ibaurr/world-class-website-design/blob/main/evals/convergence.py) is the cheap way to test it: it measures, without a judge, whether builds made with this step still land on the fonts, accent, and page structure that baseline builds converge on. Its limits are in the [evals README](https://github.com/ibaurr/world-class-website-design/blob/main/evals/README.md). The first batch measured with it ([Plan A](https://github.com/ibaurr/world-class-website-design/blob/main/evals/pilots/plan-a/README.md), three builds per brief) found the following:
  - **What moved:** with this step, builds left the baseline's fonts and page structure.
  - **What converged:** they converged on something else. One pairing (Besley with Geologica) recurred on two briefs, because filtering by tone narrowed the pool, and a sticky split layout appeared in 7 of 9 builds, because it was dealt in every direction for the default sections.
  - **The lesson:** a dealt option that keeps being chosen becomes the new default.
  - **What changed since:** the pool now has at least five pairings outside the common tier for every tone. A tone makes its pairings about three times likelier instead of up to 144 times. Three asset-free patterns ([long read](composition.md#long-read-long-read), [spec table](composition.md#spec-table-spec-table), [disclosure list](composition.md#disclosure-list-disclosure-list)) widen the choice for stories, features, and steps. [Plan B](https://github.com/ibaurr/world-class-website-design/blob/main/evals/pilots/plan-b/README.md) measured that:
  - **What moved:** Besley with Geologica disappeared, and every builder attempted the research.
  - **What converged:** Young Serif took its place in 4 of 9 builds, chosen by the builder from the three it was dealt, and the sticky split was still on 6 of 9 pages.
  - **What changed since:** the seed now assigns the direction to build, the site checker warns when neighbouring sections share a layout or a page has more than one sticky split, and the research must measure real sites, not galleries. [Plan C](https://github.com/ibaurr/world-class-website-design/blob/main/evals/pilots/plan-c/README.md) measured that:
  - **What moved:** 8 display fonts in 9 builds, the most repeated used twice, both times as the dealt pairing; 6 of 9 builders built the assigned direction unchanged, and the overrides cited the brief.
  - **What is left:** two builders chose their own seed, which the dealer allowed, and two said they measured references but kept no output. Lower convergence is not better design, so this batch was then scored blind by a model judge. With-skill builds scored 8.8 points higher on a 100-point scale, +10.4 and +14.2 on two briefs and +1.9 on the third, whose brief hands every builder its concept. That is one judge and three builds per cell, and with-skill builds also ran about five times as long.
  - **What changed since:** the dealer refuses a seed the builder chooses and logs every draw, the skill asks for teardowns to stay in the project, and `check_report.py --project` compares the report's seeds and measurement claims with those files. No batch has measured this yet.
