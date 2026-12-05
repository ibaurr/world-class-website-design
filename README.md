# World-Class Website Design

A reusable Agent Skill for research-led website design, redesign, frontend implementation, and polished motion experiences.

It gives compatible coding agents a repeatable process for understanding a project, researching design references, establishing a distinct creative direction, implementing the experience, and reviewing the rendered result.

## What it covers

- Design research with a **reference-comparison table** recording observations, adaptations, and rationale.
- Brand-aware creative direction and an explicit design brief, with an ambition level, a one-sentence big idea, and a specified signature moment.
- A [recipe library](plugins/world-class-website-design/skills/world-class-website-design/references/recipes/README.md) of eleven browser-tested interaction and texture techniques (split-text and image reveals, magnetic buttons, marquees, scroll-driven CSS, pinned sequences, view transitions, preloaders, horizontal scroll, shader backgrounds, procedural textures), each with reduced-motion, mobile, and failure-mode handling.
- [Art direction](plugins/world-class-website-design/skills/world-class-website-design/references/art-direction.md): typeface starting points with verified licenses (including Arabic), type-led treatments, and building a visual language without photography.
- Ready-made [templates](plugins/world-class-website-design/skills/world-class-website-design/references/templates/): a creative-brief template, a final-report template that matches the report contract, and a `tokens.css` starter (fluid type, spacing, color roles with dark mode, motion tokens).
- A site teardown script that measures real reference sites (type scale, colors, spacing, motion timing, libraries, screenshots) so research rests on evidence.
- Typography: font loading, variable type scales, line length, multilingual scripts, and RTL layouts.
- Accessibility: keyboard, visible focus, contrast, forms, screen-reader behavior, reflow, and reduced motion.
- Meaningful content for empty, loading, error, validation, and success states.
- Website redesigns that preserve existing identity and functionality.
- Responsive, accessible frontend implementation and selective premium motion.
- Visual QA, iterative refinement, and repeatable documentation contract checks.

## Installation

The skill is packaged as a plugin. An install copies only the skill folder (about 1 MB), not this repository's evaluation data, and updates need no git commands from you. The same manifests serve Claude Code and Codex; OpenCode loads the skill from a catalog in the same folder.

### Claude Code

```text
/plugin install world-class-website-design --marketplace ibaurr/world-class-website-design
```

That adds this repository as a marketplace and installs the plugin, for you across all projects (needs Claude Code 2.1.275 or later). On older versions, or to keep the marketplace clone small, do it in two steps:

```text
/plugin marketplace add ibaurr/world-class-website-design --sparse .claude-plugin plugins
/plugin install world-class-website-design@world-class-website-design
```

Claude uses the skill on its own for website work, or when asked to "use the world-class-website-design skill". Its full name is `/world-class-website-design:world-class-website-design`. `claude plugin list` shows the installed version, which is the commit it came from.

**Updates.** Claude Code does not auto-update third-party marketplaces unless you turn it on: in `/plugin`, open Marketplaces, choose this one, and enable auto-update. Or update by hand, then start a new session or run `/reload-plugins`:

```bash
claude plugin marketplace update world-class-website-design
claude plugin update world-class-website-design@world-class-website-design
```

**For a team.** Run `claude plugin marketplace add ibaurr/world-class-website-design --scope project` and `claude plugin install world-class-website-design@world-class-website-design --scope project` in the project, and commit `.claude/settings.json`. Each teammate still runs the install command once in their clone; the settings only make the plugin known and enabled.

### Codex

```bash
codex plugin marketplace add ibaurr/world-class-website-design --sparse .claude-plugin --sparse plugins
codex plugin add world-class-website-design@world-class-website-design
```

You can also install it from `/plugins` in Codex once the marketplace is added. Start a new session to use it. To update, run `codex plugin marketplace upgrade world-class-website-design`; that refreshes the installed copy too.

### OpenCode

OpenCode does not install Claude Code or Codex plugins, but it loads skills from an HTTP catalog. Add this to `opencode.json` in the project, or to `~/.config/opencode/opencode.json` for every project:

```json
{
  "skills": {
    "urls": ["https://raw.githubusercontent.com/ibaurr/world-class-website-design/main/plugins/world-class-website-design/skills/"]
  }
}
```

OpenCode downloads the skill and fetches it again whenever the catalog's version changes, which happens with every change to the skill. `opencode debug skill` lists it once loaded. Newer OpenCode releases also accept a plain list (`"skills": ["https://…"]`), but 1.15 rejects that form; the object form works in both.

### Other agents

Any agent that reads Agent Skills folders (a folder with a `SKILL.md`) can use the skill folder directly. Copy `plugins/world-class-website-design/skills/world-class-website-design/` into the agent's skills folder, for example `.agents/skills/` or `.claude/skills/`:

```bash
git clone --depth 1 https://github.com/ibaurr/world-class-website-design.git /tmp/wcwd
cp -r /tmp/wcwd/plugins/world-class-website-design/skills/world-class-website-design .agents/skills/
```

Copy it rather than cloning into your project: a clone inside your repository is a nested Git repository, which Git records as an empty folder for everyone else. A copy does not update itself; repeat the copy to update.

### Moving from a cloned install

Earlier versions of this README said to clone the repository into `.claude/skills/` or `.agents/skills/`. Those clones keep working after a pull: the `SKILL.md` at the repository root now points the agent at the skill's new place and suggests the plugin. To switch, install the plugin as above and delete the clone, or the skill loads twice.

### What the scripts need

The skill's scripts need Python 3. The reference teardown and the site checker also need Playwright (`pip install playwright && python3 -m playwright install chromium`). Without it, the skill says to do those checks by hand and report that they were not measured.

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

Only `plugins/world-class-website-design/` is installed. Everything else is for developing and evaluating the skill.

```text
world-class-website-design/
├── .claude-plugin/
│   └── marketplace.json       (the marketplace Claude Code and Codex install from)
├── plugins/world-class-website-design/
│   ├── .claude-plugin/plugin.json
│   └── skills/
│       ├── index.json         (the OpenCode catalog, generated by tools/build_catalog.py)
│       └── world-class-website-design/
│           ├── SKILL.md
│           ├── references/
│           │   ├── design-principles.md
│           │   ├── motion-and-scrolling.md
│           │   ├── design-research.md
│           │   ├── creative-ambition.md
│           │   ├── divergence.md          (break the defaults: method and evidence)
│           │   ├── composition.md         (section patterns, browser-tested)
│           │   ├── recipes/               (index, eleven recipes, and the demos they are generated from)
│           │   ├── templates/             (tokens.css, brief.md, final-report.md)
│           │   ├── art-direction.md
│           │   ├── typography.md
│           │   ├── accessibility.md
│           │   ├── content-design.md
│           │   └── testing-and-qa.md
│           └── scripts/
│               ├── analyze_site.py        (measures a reference site)
│               ├── diverge.py             (deals distinct type, colour, and layout directions)
│               ├── check_site.py          (measures a generated site)
│               ├── check_report.py        (checks a final report against its contract and evidence)
│               ├── refresh_font_pool.py   (verifies the font pool against Google Fonts)
│               ├── sync_recipes.py        (keeps recipe code in step with the demos)
│               ├── data/                  (font pool, pattern list)
│               └── test_*.py
├── SKILL.md                   (points clones made with the old install at the skill's new place)
├── tools/
│   ├── check_skill.py         (the repository contract check)
│   └── build_catalog.py       (writes the OpenCode catalog)
├── evals/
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
│   ├── pilots/                (the recorded batches)
│   └── fixtures/              (sites used to test the tooling)
├── README.md
├── LICENSE
└── .github/workflows/
    └── skill-checks.yml
```

The commands below run from a clone of this repository, with the skill folder in a shell variable:

```bash
SKILL=plugins/world-class-website-design/skills/world-class-website-design
```

## Measuring reference sites

The skill can measure a live reference instead of guessing from a screenshot. The script needs Playwright, which is optional and used only by this script:

```bash
pip install playwright && python3 -m playwright install chromium
python3 "$SKILL/scripts/analyze_site.py" https://example.com --out teardown/example
```

It writes `teardown.md`, `teardown.json`, and scroll-depth screenshots. Add `--reduced-motion` to see the reduced-motion rendering, `--viewport 390x844` for mobile, and `--shots N` to change the screenshot count. The output is evidence for the reference-comparison table; it is not a spec to copy. See [design research](plugins/world-class-website-design/skills/world-class-website-design/references/design-research.md) for what it can and cannot see.

## Breaking the defaults

Two independent builds of one brief chose the same fonts, the same peach accent, and the same page structure (see the [pilot](evals/pilots/studio-portfolio/README.md)). A model cannot reliably escape its own habits by being told to, so the skill deals directions from outside them:

```bash
python3 "$SKILL/scripts/diverge.py" --tone calm,literary --sections list,narrative,facts,cta,footer
python3 "$SKILL/scripts/diverge.py" --scripts latin,arabic --has two-sides              # a bilingual brief
```

Every draw is appended to `deals.jsonl` in the current folder, and `--seed` only repeats a draw already logged there, so the builder cannot pick a seed it likes.

It prints three directions, each a type pairing, a palette, a hero, and a pattern for every section. The type pool is verified against Google Fonts and leaves out the most popular hundred families; the palettes are computed with contrast floors enforced (ink 12:1, muted ink and accent 4.5:1) and avoid the peach and violet hues generated sites default to; the patterns come from [`references/composition.md`](plugins/world-class-website-design/skills/world-class-website-design/references/composition.md), and none that needs an asset the project lacks is dealt. Read [diverging from the defaults](plugins/world-class-website-design/skills/world-class-website-design/references/divergence.md) for the method and for what this does and does not guarantee. A first batch of 18 builds ([Plan A](evals/pilots/plan-a/README.md)) found that it moves builds off the baseline's fonts and page structure, and that it creates defaults of its own. Whether it improves results has not been measured; the [evaluation](evals/README.md) is how to find out.

`python3 "$SKILL/scripts/refresh_font_pool.py" --check` (needs network) tells you whether the font pool still matches Google Fonts.

## Recipes

[`references/recipes/`](plugins/world-class-website-design/skills/world-class-website-design/references/recipes/README.md) holds working implementations of common high-end interactions. Each recipe covers when to use it, when not to, copy-ready code, reduced-motion and mobile behavior, performance, and the pitfalls found while testing.

The code in each recipe is generated from a runnable page in `$SKILL/references/recipes/demos/`, so documentation cannot drift from what was tested:

```bash
python3 "$SKILL/scripts/sync_recipes.py"            # check; fails if a recipe differs from its demo
python3 "$SKILL/scripts/sync_recipes.py" --write    # regenerate recipe code blocks after editing a demo
```

To run the browser tests for every recipe (default behavior, reduced motion, phone, and failure paths), install Playwright as above and run:

```bash
(cd "$SKILL" && python3 -m unittest scripts.test_recipes -v)
```

These tests run in Chromium only, and the pinned-sequence demo loads GSAP from a CDN, so it needs network access. They do not replace testing in Safari, Firefox, and on real devices.

## Evaluating the skill

[`evals/README.md`](evals/README.md) describes how to test whether the skill actually improves generated websites. It provides five fixed briefs, a scoring rubric, a checker that measures a generated site (overflow, words split mid-word, semantics, contrast, keyboard focus, no-JavaScript content, reduced motion, links, weight), a runner that does the builds headless in isolated folders and records what each one cost, a tool that builds blinded copies for judges, a convergence metric that measures how alike builds are without a judge, and an aggregator that compares a baseline with a with-skill condition without averaging away critical blockers.

```bash
python3 "$SKILL/scripts/check_site.py" path/to/site --out evals/out/my-run     # needs Playwright
python3 evals/aggregate.py evals/results
```

The tooling is built and tested. One single-run pilot has been done (see [`evals/pilots/studio-portfolio`](evals/pilots/studio-portfolio/README.md)), and three 18-build convergence batches, each after fixing what the one before found (see [`evals/pilots/plan-a`](evals/pilots/plan-a/README.md), [`evals/pilots/plan-b`](evals/pilots/plan-b/README.md), and [`evals/pilots/plan-c`](evals/pilots/plan-c/README.md)). Plan C's 18 sites were then scored blind by a model judge (`claude-opus-5-5`, two passes each). With-skill builds scored 8.8 points higher on a 100-point scale: +10.4 and +14.2 on two briefs, where every with-skill build beat every baseline, and +1.9 on the third. That is one model judge with no human check, three builds per cell, and with-skill builds that ran about five times as long, so it is evidence, not proof.

## Testing and verification

Run the dependency-free repository checks:

```bash
python3 tools/check_skill.py
python3 tools/build_catalog.py --check
python3 -m unittest discover -s "$SKILL/scripts" -p "test_*.py"
```

The first validates the skill's metadata, reference links, research-table contract, key test cases, installation documentation, and packaging: the marketplace and plugin manifests agree, and every link in the skill resolves inside the installed folder. The second fails when the OpenCode catalog does not list the skill's tracked files; after adding, removing, or changing a file in the skill, stage it and run `python3 tools/build_catalog.py` to rewrite the catalog. The third runs offline unit tests for the teardown script, the direction dealer (including property tests that every palette it produces meets its contrast floors), and the font-pool and pattern data; it needs neither a browser nor Playwright. GitHub Actions runs all three on pull requests and pushes to main, and `claude plugin validate .` checks the manifests if you have Claude Code. None of them tests actual rendered websites. For a website produced by the skill, use the browser/functional regression procedure in [testing and QA](plugins/world-class-website-design/skills/world-class-website-design/references/testing-and-qa.md).

## Contributing

Suggestions and improvements are welcome. Keep the skill reusable, brand-agnostic, accessible, and grounded in practical design and implementation principles.

## License

MIT. See [LICENSE](LICENSE).
