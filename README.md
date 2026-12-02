# World-Class Website Design

A reusable Agent Skill for research-led website design, redesign, frontend implementation, and polished motion experiences.

It gives compatible coding agents a repeatable process for understanding a project, researching design references, establishing a distinct creative direction, implementing the experience, and reviewing the rendered result.

## What it covers

- Design research with a **reference-comparison table** recording observations, adaptations, and rationale.
- Brand-aware creative direction and an explicit design brief, with an ambition level, a one-sentence big idea, and a specified signature moment.
- A [recipe library](references/recipes/README.md) of eleven browser-tested interaction and texture techniques (split-text and image reveals, magnetic buttons, marquees, scroll-driven CSS, pinned sequences, view transitions, preloaders, horizontal scroll, shader backgrounds, procedural textures), each with reduced-motion, mobile, and failure-mode handling.
- [Art direction](references/art-direction.md): typeface starting points with verified licenses (including Arabic), type-led treatments, and building a visual language without photography.
- Ready-made [templates](references/templates/): a creative-brief template, a final-report template that matches the report contract, and a `tokens.css` starter (fluid type, spacing, color roles with dark mode, motion tokens).
- A site teardown script that measures real reference sites (type scale, colors, spacing, motion timing, libraries, screenshots) so research rests on evidence.
- Typography: font loading, variable type scales, line length, multilingual scripts, and RTL layouts.
- Accessibility: keyboard, visible focus, contrast, forms, screen-reader behavior, reflow, and reduced motion.
- Meaningful content for empty, loading, error, validation, and success states.
- Website redesigns that preserve existing identity and functionality.
- Responsive, accessible frontend implementation and selective premium motion.
- Visual QA, iterative refinement, and repeatable documentation contract checks.

## Installation

Prerequisites: Git 2.37 or later and a compatible installation of Claude Code or Codex. Windows users can run the commands in Git Bash or WSL.

The commands below are a sparse clone: they check out `SKILL.md`, `references/`, and `scripts/` (about 0.6 MB), which is everything the skill uses. They leave out `evals/`, which holds the evaluation tooling and every site the pilots built. Those are for developing the skill, and an agent reading them would see the very defaults the skill steers away from. Updates still work with `git pull`.

### Claude Code (project-level)

Run this **from the root of the website project**. The skill is then available only to that project's agent sessions.

```bash
git clone --depth 1 --filter=blob:none --sparse https://github.com/ibaurr/world-class-website-design.git .claude/skills/world-class-website-design
git -C .claude/skills/world-class-website-design sparse-checkout set references scripts
```

**Verification:** Confirm the file exists with `test -f .claude/skills/world-class-website-design/SKILL.md && echo "Skill installed"`. Start a fresh Claude Code session in this project and ask, "Which website design skill is available?" If your version supports the skills listing or slash-command discovery, check for `world-class-website-design`. Ask Claude Code to use the skill on a test page and verify it follows the research/design/QA workflow. Skill discovery and invocation can vary by client version.

### Claude Code (user-level)

To have the skill in every project without a copy in each, install it once in your home folder instead:

```bash
git clone --depth 1 --filter=blob:none --sparse https://github.com/ibaurr/world-class-website-design.git ~/.claude/skills/world-class-website-design
git -C ~/.claude/skills/world-class-website-design sparse-checkout set references scripts
```

### Codex (project-level)

Run this **from the root of the website project**:

```bash
git clone --depth 1 --filter=blob:none --sparse https://github.com/ibaurr/world-class-website-design.git .agents/skills/world-class-website-design
git -C .agents/skills/world-class-website-design sparse-checkout set references scripts
```

**Verification:** Confirm the file exists with `test -f .agents/skills/world-class-website-design/SKILL.md && echo "Skill installed"`. Start a fresh Codex session from the project directory and request, "Use the $world-class-website-design skill to review this website." Where supported, use Codex's skill picker/listing to confirm discovery. Validate that it produces an actual reference-comparison table and reports tests performed, rather than merely claiming it used the skill.

### Your project's own Git repository

A project-level install is a Git clone inside your project's repository. Do not commit it as it is: Git records only a pointer to the nested clone, without the information needed to fetch it, so teammates and CI get an empty folder. Choose one:

- **Each person installs it.** Add the folder to the project's `.gitignore` (`.claude/skills/world-class-website-design/` or `.agents/skills/world-class-website-design/`), or use the user-level install.
- **The project pins it.** Add it as a submodule instead of cloning it:

  ```bash
  git submodule add https://github.com/ibaurr/world-class-website-design.git .claude/skills/world-class-website-design
  git -C .claude/skills/world-class-website-design sparse-checkout set references scripts
  ```

  The submodule records the exact commit, so everyone gets the same version. Teammates fetch it with `git submodule update --init`. The sparse checkout is a local setting, so each of them runs the second command too, or they also get `evals/`.

### Updating an existing installation

```bash
git -C .claude/skills/world-class-website-design pull --ff-only
# Or for Codex:
git -C .agents/skills/world-class-website-design pull --ff-only
```

These commands assume the destination is a Git clone. If the directory already exists and is not a clone, inspect or remove it before running the installation command; do not overwrite local files blindly.

An installation made before the sparse install has all of `evals/`. To trim it, run the `sparse-checkout set references scripts` command above on it once.

For other installation locations or changes in discovery behavior, consult the current [Claude Code skills docs](https://code.claude.com/docs/en/skills) and [Codex skills docs](https://developers.openai.com/codex/skills).

## Usage

For an existing site:

```text
Use the world-class-website-design skill to redesign this existing website.
Inspect the existing product, brand, pages, and codebase first. Preserve essential
functionality. Produce a concise reference-comparison table and creative-direction
brief, implement the redesign, and review the actual rendered result.
```

For a new website:

```text
Use the world-class-website-design skill to design and build this website from
the brief. Define a distinctive visual direction, explain the references you
adapted and why, build responsive and accessible pages, and verify the results.
```

## Design philosophy

The skill is not a fixed template. Every project should establish its own visual identity and balance compelling design with usable, accessible interaction. Smooth/eased scrolling is a preference when it genuinely improves the experience; never sacrifice natural scrolling, accessibility, or performance to achieve it. Optional pinned sections, parallax, and scroll-driven storytelling should justify their complexity.

## Repository structure

```text
world-class-website-design/
├── SKILL.md
├── README.md
├── LICENSE
├── references/
│   ├── design-principles.md
│   ├── motion-and-scrolling.md
│   ├── design-research.md
│   ├── creative-ambition.md
│   ├── divergence.md          (break the defaults: method and evidence)
│   ├── composition.md         (section patterns, browser-tested)
│   ├── recipes/
│   │   ├── README.md          (index)
│   │   ├── <recipe>.md        (eleven recipes)
│   │   └── demos/             (runnable pages the recipes are generated from)
│   ├── templates/
│   │   ├── tokens.css
│   │   ├── brief.md
│   │   └── final-report.md
│   ├── art-direction.md
│   ├── typography.md
│   ├── accessibility.md
│   ├── content-design.md
│   └── testing-and-qa.md
├── scripts/
│   ├── analyze_site.py
│   ├── test_analyze_site.py
│   ├── sync_recipes.py
│   ├── test_sync_recipes.py
│   ├── test_recipes.py
│   ├── test_templates.py
│   ├── diverge.py             (deals distinct type, colour, and layout directions)
│   ├── test_diverge.py
│   ├── refresh_font_pool.py   (verifies the font pool against Google Fonts)
│   ├── test_font_pool.py
│   ├── test_composition.py
│   ├── check_site.py          (measures a built site; the skill runs it in QA)
│   ├── check_report.py        (checks the final report and its evidence files)
│   ├── data/                  (font pool, pattern list)
│   └── check_skill.py
├── evals/                     (not installed: for developing the skill)
│   ├── README.md              (how to run a baseline-versus-skill evaluation)
│   ├── rubric.md
│   ├── judge-prompt.md
│   ├── briefs/                (five fixed test briefs)
│   ├── blind_copy.py          (blinded judge copies and answer key)
│   ├── convergence.py         (how alike builds are, with no judge)
│   ├── run_builds.py          (runs the builds headless and records their cost)
│   ├── run_judges.py          (scores blinded sites with a model judge, headless)
│   ├── docker/                (the container each build runs in)
│   ├── aggregate.py
│   └── fixtures/              (sites used to test the tooling)
└── .github/workflows/
    └── skill-checks.yml
```

## Measuring reference sites

The skill can measure a live reference instead of guessing from a screenshot. The script needs Playwright, which is optional and used only by this script:

```bash
pip install playwright && python3 -m playwright install chromium
python3 scripts/analyze_site.py https://example.com --out teardown/example
```

It writes `teardown.md`, `teardown.json`, and scroll-depth screenshots. Add `--reduced-motion` to see the reduced-motion rendering, `--viewport 390x844` for mobile, and `--shots N` to change the screenshot count. The output is evidence for the reference-comparison table; it is not a spec to copy. See [design research](references/design-research.md) for what it can and cannot see.

## Breaking the defaults

Two independent builds of one brief chose the same fonts, the same peach accent, and the same page structure (see the [pilot](evals/pilots/studio-portfolio/README.md)). A model cannot reliably escape its own habits by being told to, so the skill deals directions from outside them:

```bash
python3 scripts/diverge.py --tone calm,literary --sections list,narrative,facts,cta,footer
python3 scripts/diverge.py --scripts latin,arabic --has two-sides              # a bilingual brief
```

Every draw is appended to `deals.jsonl` in the current folder, and `--seed` only repeats a draw already logged there, so the builder cannot pick a seed it likes.

It prints three directions, each a type pairing, a palette, a hero, and a pattern for every section. The type pool is verified against Google Fonts and leaves out the most popular hundred families; the palettes are computed with contrast floors enforced (ink 12:1, muted ink and accent 4.5:1) and avoid the peach and violet hues generated sites default to; the patterns come from [`references/composition.md`](references/composition.md), and none that needs an asset the project lacks is dealt. Read [diverging from the defaults](references/divergence.md) for the method and for what this does and does not guarantee. A first batch of 18 builds ([Plan A](evals/pilots/plan-a/README.md)) found that it moves builds off the baseline's fonts and page structure, and that it creates defaults of its own. Whether it improves results has not been measured; the [evaluation](evals/README.md) is how to find out.

`python3 scripts/refresh_font_pool.py --check` (needs network) tells you whether the font pool still matches Google Fonts.

## Recipes

[`references/recipes/`](references/recipes/README.md) holds working implementations of common high-end interactions. Each recipe covers when to use it, when not to, copy-ready code, reduced-motion and mobile behavior, performance, and the pitfalls found while testing.

The code in each recipe is generated from a runnable page in `references/recipes/demos/`, so documentation cannot drift from what was tested:

```bash
python3 scripts/sync_recipes.py            # check; fails if a recipe differs from its demo
python3 scripts/sync_recipes.py --write    # regenerate recipe code blocks after editing a demo
```

To run the browser tests for every recipe (default behavior, reduced motion, phone, and failure paths), install Playwright as above and run:

```bash
python3 -m unittest scripts.test_recipes -v
```

These tests run in Chromium only, and the pinned-sequence demo loads GSAP from a CDN, so it needs network access. They do not replace testing in Safari, Firefox, and on real devices.

## Evaluating the skill

[`evals/README.md`](evals/README.md) describes how to test whether the skill actually improves generated websites. It provides five fixed briefs, a scoring rubric, a checker that measures a generated site (overflow, words split mid-word, semantics, contrast, keyboard focus, no-JavaScript content, reduced motion, links, weight), a runner that does the builds headless in isolated folders and records what each one cost, a tool that builds blinded copies for judges, a convergence metric that measures how alike builds are without a judge, and an aggregator that compares a baseline with a with-skill condition without averaging away critical blockers.

```bash
python3 scripts/check_site.py path/to/site --out evals/out/my-run     # needs Playwright
python3 evals/aggregate.py evals/results
```

The tooling is built and tested. One single-run pilot has been done (see [`evals/pilots/studio-portfolio`](evals/pilots/studio-portfolio/README.md)), and three 18-build convergence batches, each after fixing what the one before found (see [`evals/pilots/plan-a`](evals/pilots/plan-a/README.md), [`evals/pilots/plan-b`](evals/pilots/plan-b/README.md), and [`evals/pilots/plan-c`](evals/pilots/plan-c/README.md)). Plan C's 18 sites were then scored blind by a model judge (`claude-opus-5-5`, two passes each). With-skill builds scored 8.8 points higher on a 100-point scale: +10.4 and +14.2 on two briefs, where every with-skill build beat every baseline, and +1.9 on the third. That is one model judge with no human check, three builds per cell, and with-skill builds that ran about five times as long, so it is evidence, not proof.

## Testing and verification

Run the dependency-free repository contract test:

```bash
python3 scripts/check_skill.py
python3 -m unittest discover -s scripts -p "test_*.py"
```

The second command runs offline unit tests for the teardown script, the direction dealer (including property tests that every palette it produces meets its contrast floors), and the font-pool and pattern data; it needs neither a browser nor Playwright. GitHub Actions runs both checks on pull requests and pushes to main. The contract check validates the skill's metadata, reference links, research-table contract, key test cases, and installation documentation. Neither check tests actual rendered websites. For a website produced by the skill, use the browser/functional regression procedure in [testing and QA](references/testing-and-qa.md).

## Contributing

Suggestions and improvements are welcome. Keep the skill reusable, brand-agnostic, accessible, and grounded in practical design and implementation principles.

## License

MIT. See [LICENSE](LICENSE).
