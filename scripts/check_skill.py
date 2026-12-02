#!/usr/bin/env python3
"""Dependency-free contract check for the agent skill repository.

This tests skill metadata and instruction coverage, not generated websites.
"""
from pathlib import Path
import py_compile
import re
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
errors = []


def read(path: str) -> str:
    file = ROOT / path
    if not file.is_file():
        errors.append(f"Missing file: {path}")
        return ""
    return file.read_text(encoding="utf-8")


def require(label: str, text: str, items: list[str]) -> None:
    for item in items:
        if item.casefold() not in text.casefold():
            errors.append(f"{label}: missing required phrase: {item}")


skill = read("SKILL.md")
readme = read("README.md")
research = read("references/design-research.md")
typography = read("references/typography.md")
accessibility = read("references/accessibility.md")
content = read("references/content-design.md")
testing = read("references/testing-and-qa.md")
ambition = read("references/creative-ambition.md")
read("references/design-principles.md")
read("references/motion-and-scrolling.md")

if not re.match(r"\A---\nname: world-class-website-design\ndescription: .+\n---\n", skill):
    errors.append("SKILL.md: invalid or missing Agent Skills frontmatter")

for path in sorted(set(re.findall(r"references/[\w-]+\.md", skill))):
    read(path)

require("SKILL.md", skill, [
    "reference-comparison table", "references/typography.md",
    "references/accessibility.md", "references/content-design.md",
    "references/testing-and-qa.md", "references/creative-ambition.md",
    "ambition level", "big idea", "signature moment", "scripts/analyze_site.py",
    "scripts/check_site.py", "could not be measured",
    "references/art-direction.md", "references/templates/brief.md",
    "references/templates/final-report.md", "references/templates/tokens.css",
])
require("Art direction", read("references/art-direction.md"), [
    "SIL Open Font License", "letter-spacing", "recipes/procedural-texture.md", "Fontshare",
    "placeholder", "I did not verify",
])
require("Design research", research, [
    "| Reference", "| Observed", "| Adapted", "| Why",
    "No external reference verified", "scripts/analyze_site.py", "--reduced-motion", "no web search tool",
    "not measured", "without its styles", "not of a gallery page",
])
require("Creative ambition", ambition, [
    "restrained", "expressive", "experimental", "big idea", "signature moment",
    "reduced motion", "mobile", "guardrails",
])
require("Typography", typography, [
    "font-display", "woff2", "clamp()", "line length",
    'dir="rtl"', 'lang="ar"', "logical properties",
])
require("Accessibility", accessibility, [
    "keyboard navigation", "visible focus", "contrast",
    "accessible forms", "screen reader", "4.5:1", "3:1",
])
require("Content design", content, [
    "empty", "loading", "error", "success", "validation", "microcopy",
])
require("Testing", testing, [
    "320px", "768px", "1440px", "python3 scripts/check_skill.py",
    "manual", "documentation contract test",
    "scripts/check_site.py", "could not be measured", "heuristics", "does **not** test whether forms work",
    "page structure",
])
require("README", readme, [
    ".claude/skills/world-class-website-design",
    ".agents/skills/world-class-website-design",
    "python3 scripts/check_skill.py",
    "verification", "scripts/analyze_site.py", "unittest discover",
    "references/recipes/README.md", "scripts/sync_recipes.py", "scripts.test_recipes",
])
require("SKILL.md recipes", skill, ["references/recipes/README.md"])
require("README (install)", readme, [
    "--sparse", "sparse-checkout set references scripts", "~/.claude/skills/world-class-website-design",
    "git submodule add", ".gitignore", "empty folder",
])

# The install checks out only the root files, references/, and scripts/. What the agent reads must not point into the
# rest: a relative link to evals/ is dead in an installed copy, and a command there cannot run.
INSTALLED_DOCS = [ROOT / "SKILL.md", *sorted((ROOT / "references").rglob("*.md"))]
for doc in INSTALLED_DOCS:
    rel = doc.relative_to(ROOT).as_posix()
    text = doc.read_text(encoding="utf-8")
    for target in re.findall(r"\]\(((?:\.\./)*evals/[^)\s]*)\)", text):
        errors.append(f"{rel}: relative link to {target} is dead in an installed copy; link to GitHub instead")
    for script in sorted(set(re.findall(r"python3? ((?:evals|scripts)/[\w/.-]+\.py)", text))):
        if script.startswith("evals/"):
            errors.append(f"{rel}: tells the agent to run {script}, which is not installed; it belongs in scripts/")
        elif not (ROOT / script).is_file():
            errors.append(f"{rel}: tells the agent to run {script}, which does not exist")

# Recipe library: every recipe has the required sections, appears in the index,
# has a demo page, and its code blocks match that demo exactly.
sys.path.insert(0, str(ROOT / "scripts"))
import sync_recipes  # noqa: E402  (stdlib-only, so this check stays dependency-free)

RECIPE_PARTS = [
    "## When to use", "## When not to use", "## Code", "## Reduced motion",
    "## Mobile and touch", "## Performance", "## Pitfalls",
    "**Demo:**", "**Dependencies:**", "**Verified:**",
]
recipes_index = read("references/recipes/README.md")
recipe_files = [p for p in sorted((ROOT / "references" / "recipes").glob("*.md")) if p.stem != "README"]
if not recipe_files:
    errors.append("references/recipes: no recipes found")
for recipe in recipe_files:
    rel = recipe.relative_to(ROOT).as_posix()
    require(rel, recipe.read_text(encoding="utf-8"), RECIPE_PARTS)
    if f"({recipe.name})" not in recipes_index:
        errors.append(f"references/recipes/README.md: index does not link {recipe.name}")
for demo in sorted((ROOT / "references" / "recipes" / "demos").glob("*.html")):
    if not (ROOT / "references" / "recipes" / f"{demo.stem}.md").is_file():
        errors.append(f"references/recipes/demos/{demo.name}: demo has no recipe write-up")
errors += sync_recipes.run(write=False)

# Evals: the briefs, rubric, judge prompt, and docs must all be present and consistent.
BRIEF_PARTS = ["## Provided facts", "## Not provided", "## Prompt", "Use the world-class-website-design skill"]
brief_files = sorted((ROOT / "evals" / "briefs").glob("*.md"))
if len(brief_files) < 5:
    errors.append(f"evals/briefs: expected at least 5 briefs, found {len(brief_files)}")
for brief in brief_files:
    require(brief.relative_to(ROOT).as_posix(), brief.read_text(encoding="utf-8"), BRIEF_PARTS)
require("Eval rubric", read("evals/rubric.md"), [
    "Design 40%", "Usability 30%", "Creativity 20%", "Content 10%",
    "awwwards.com/about-evaluation", "interpretation", "critical blockers", "never averaged",
])
require("Eval judge prompt", read("evals/judge-prompt.md"), ["do not tell the judge", "unverified", "invented_claims"])
require("Evals README", read("evals/README.md"), [
    "check_site.py", "check_report.py", "aggregate.py", "blind_copy.py", "at least **3 runs per cell**", "blind",
    "could not be measured", "answer key", "mid-word",
])
require("Eval rubric (word breaks)", read("evals/rubric.md"), ["words broken mid-word"])
require("Evals README (convergence)", read("evals/README.md"), ["convergence.py", "similarity between builds", "not a quality score", "cannot separate"])
require("README (convergence)", readme, ["convergence.py"])
require("Evals README (runner)", read("evals/README.md"), ["run_builds.py", "--max-budget-usd", "What it cannot control", "fake claude"])
require("README (runner)", readme, ["run_builds.py", "run_judges.py"])
require("Evals README (judges)", read("evals/README.md"), ["run_judges.py", "read-only", "not the builders' model"])
require("Plan C (scores)", read("evals/pilots/plan-c/README.md"), ["Quality, scored blind", "scores/scores.md", "More time, or the method?"])
require("Evals README (Plan A)", read("evals/README.md"), ["pilots/plan-a/README.md", "test_plan_a", "pilots/plan-b/README.md", "test_plan_b",
                                                         "pilots/plan-c/README.md", "test_plan_c"])
for plan in ("plan-b", "plan-c"):
    if not (ROOT / "evals" / "pilots" / plan / "README.md").is_file():
        errors.append(f"Missing evals/pilots/{plan}/README.md")
if not (ROOT / "evals" / "pilots" / "plan-a" / "README.md").is_file():
    errors.append("Missing evals/pilots/plan-a/README.md")
if not (ROOT / "scripts" / "data" / "popular-fonts.json").is_file():
    errors.append("Missing scripts/data/popular-fonts.json")
require("Eval judge prompt (blinding)", read("evals/judge-prompt.md"), ["blind_copy.py"])
require("README evals", readme, ["evals/README.md"])
require("SKILL.md (research)", skill, ["web search or web fetch tool", "not reasons to skip it", "No external reference verified",
                                       "never cite a gallery page", "without its styles", "two or three of the real sites",
                                       "display and text fonts"])
require("SKILL.md (divergence)", skill, ["references/divergence.md", "references/composition.md", "scripts/diverge.py", "obvious answer",
                                         "build the one it assigns", "preference is not a reason", "Do not pass `--seed`",
                                         "deals.jsonl", "never in `/tmp`"])
require("SKILL.md (structure)", skill, ["page structure", "every structure warning"])
require("Divergence", read("references/divergence.md"), [
    "obvious", "scripts/diverge.py", "scripts/refresh_font_pool.py", "common tier", "does not show how strong",
    "contrast", "has not yet been measured", "Build the assigned direction", "not reasons", "record every seed",
    "deals.jsonl", "do not pass `--seed`",
])
require("Design research (evidence)", read("references/design-research.md"), ["Run it from the project folder", "--project"])
require("Composition", read("references/composition.md"), [
    "no two neighbouring sections share a pattern", "tokens.css", "test_composition", "checks rules 1 and 5",
])
require("README (divergence)", readme, ["scripts/diverge.py", "references/divergence.md", "refresh_font_pool.py"])
require("Brief template", read("references/templates/brief.md"), ["Directions considered", "Obvious default", "Assigned direction"])
require("Final report template", read("references/templates/final-report.md"), ["Directions considered", "Obvious default"])
for data_file in ("font-pool.json", "font-pairs-source.json", "composition-patterns.json"):
    if not (ROOT / "scripts" / "data" / data_file).is_file():
        errors.append(f"Missing scripts/data/{data_file}")

# Every Python script must at least compile, and the teardown script must keep
# its optional dependency lazy so this check and CI stay dependency-free.
for script in sorted([*(ROOT / "scripts").glob("*.py"), *(ROOT / "evals").glob("*.py")]):
    try:
        with tempfile.TemporaryDirectory() as tmp:
            py_compile.compile(str(script), cfile=str(Path(tmp) / "out.pyc"), doraise=True)
    except py_compile.PyCompileError as exc:
        errors.append(f"{script.name}: does not compile: {exc.msg}")
analyze = read("scripts/analyze_site.py")
if re.search(r"^(import|from)\s+playwright", analyze, re.M):
    errors.append("scripts/analyze_site.py: playwright must be imported lazily inside capture()")
if re.search(r"^(import|from)\s+playwright", read("scripts/check_site.py"), re.M):
    errors.append("scripts/check_site.py: playwright must be imported lazily inside main()")
if not (ROOT / ".github/workflows/skill-checks.yml").is_file():
    errors.append("Missing GitHub Actions regression workflow")

if errors:
    print("Skill contract check FAILED:")
    for error in errors:
        print(f" - {error}")
    sys.exit(1)

print("Skill contract check PASSED: metadata, references, and guidance present.")
