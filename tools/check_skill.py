#!/usr/bin/env python3
"""Dependency-free contract check for the agent skill repository.

This tests skill metadata, instruction coverage, and the plugin packaging, not generated websites.
"""
from pathlib import Path
import json
import py_compile
import re
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
PLUGIN_REL = "plugins/world-class-website-design"
SKILL_REL = f"{PLUGIN_REL}/skills/world-class-website-design"
SKILL_DIR = ROOT / SKILL_REL
errors = []


def read(path: str) -> str:
    file = ROOT / path
    if not file.is_file():
        errors.append(f"Missing file: {path}")
        return ""
    return file.read_text(encoding="utf-8")


def sread(path: str) -> str:
    """Read a file of the shipped skill, by its path inside the skill folder."""
    return read(f"{SKILL_REL}/{path}")


def require(label: str, text: str, items: list[str]) -> None:
    for item in items:
        if item.casefold() not in text.casefold():
            errors.append(f"{label}: missing required phrase: {item}")


skill = sread("SKILL.md")
readme = read("README.md")
research = sread("references/design-research.md")
typography = sread("references/typography.md")
accessibility = sread("references/accessibility.md")
content = sread("references/content-design.md")
testing = sread("references/testing-and-qa.md")
ambition = sread("references/creative-ambition.md")
sread("references/design-principles.md")
sread("references/motion-and-scrolling.md")

if not re.match(r"\A---\nname: world-class-website-design\ndescription: .+\n---\n", skill):
    errors.append("SKILL.md: invalid or missing Agent Skills frontmatter")

for path in sorted(set(re.findall(r"references/[\w-]+\.md", skill))):
    sread(path)

require("SKILL.md", skill, [
    "reference-comparison table", "references/typography.md",
    "references/accessibility.md", "references/content-design.md",
    "references/testing-and-qa.md", "references/creative-ambition.md",
    "ambition level", "big idea", "signature moment", "scripts/analyze_site.py",
    "scripts/check_site.py", "could not be measured", "${CLAUDE_SKILL_DIR}", "Never write into the skill's folder",
    "references/art-direction.md", "references/templates/brief.md",
    "references/templates/final-report.md", "references/templates/tokens.css",
])
require("Art direction", sread("references/art-direction.md"), [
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
    "320px", "768px", "1440px", "python3 tools/check_skill.py",
    "manual", "documentation contract test",
    "scripts/check_site.py", "could not be measured", "heuristics", "does **not** test whether forms work",
    "page structure",
])
require("README", readme, [
    "/plugin install world-class-website-design --marketplace ibaurr/world-class-website-design",
    "codex plugin marketplace add ibaurr/world-class-website-design",
    "raw.githubusercontent.com/ibaurr/world-class-website-design/main/plugins/world-class-website-design/skills/",
    "python3 tools/check_skill.py", "python3 tools/build_catalog.py",
    "verification", "scripts/analyze_site.py", "unittest discover",
    "references/recipes/README.md", "scripts/sync_recipes.py", "scripts.test_recipes",
])
require("SKILL.md recipes", skill, ["references/recipes/README.md"])

# Recipe library: every recipe has the required sections, appears in the index,
# has a demo page, and its code blocks match that demo exactly.
sys.path.insert(0, str(SKILL_DIR / "scripts"))
import sync_recipes  # noqa: E402  (stdlib-only, so this check stays dependency-free)

RECIPE_PARTS = [
    "## When to use", "## When not to use", "## Code", "## Reduced motion",
    "## Mobile and touch", "## Performance", "## Pitfalls",
    "**Demo:**", "**Dependencies:**", "**Verified:**",
]
recipes_index = sread("references/recipes/README.md")
recipe_files = [p for p in sorted((SKILL_DIR / "references" / "recipes").glob("*.md")) if p.stem != "README"]
if not recipe_files:
    errors.append("references/recipes: no recipes found")
for recipe in recipe_files:
    rel = recipe.relative_to(SKILL_DIR).as_posix()
    require(rel, recipe.read_text(encoding="utf-8"), RECIPE_PARTS)
    if f"({recipe.name})" not in recipes_index:
        errors.append(f"references/recipes/README.md: index does not link {recipe.name}")
for demo in sorted((SKILL_DIR / "references" / "recipes" / "demos").glob("*.html")):
    if not (SKILL_DIR / "references" / "recipes" / f"{demo.stem}.md").is_file():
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
if not (SKILL_DIR / "scripts" / "data" / "popular-fonts.json").is_file():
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
require("Divergence", sread("references/divergence.md"), [
    "obvious", "scripts/diverge.py", "scripts/refresh_font_pool.py", "common tier", "does not show how strong",
    "contrast", "has not yet been measured", "Build the assigned direction", "not reasons", "record every seed",
    "deals.jsonl", "do not pass `--seed`",
])
require("Design research (evidence)", sread("references/design-research.md"), ["Run it from the project folder", "--project"])
require("Composition", sread("references/composition.md"), [
    "no two neighbouring sections share a pattern", "tokens.css", "test_composition", "checks rules 1 and 5",
])
require("README (divergence)", readme, ["scripts/diverge.py", "references/divergence.md", "refresh_font_pool.py"])
require("Brief template", sread("references/templates/brief.md"), ["Directions considered", "Obvious default", "Assigned direction"])
require("Final report template", sread("references/templates/final-report.md"), ["Directions considered", "Obvious default"])
for data_file in ("font-pool.json", "font-pairs-source.json", "composition-patterns.json"):
    if not (SKILL_DIR / "scripts" / "data" / data_file).is_file():
        errors.append(f"Missing scripts/data/{data_file}")

# Every Python script must at least compile, and the teardown script must keep
# its optional dependency lazy so this check and CI stay dependency-free.
for script in sorted([*(SKILL_DIR / "scripts").glob("*.py"), *(ROOT / "evals").glob("*.py"), *(ROOT / "tools").glob("*.py")]):
    try:
        with tempfile.TemporaryDirectory() as tmp:
            py_compile.compile(str(script), cfile=str(Path(tmp) / "out.pyc"), doraise=True)
    except py_compile.PyCompileError as exc:
        errors.append(f"{script.name}: does not compile: {exc.msg}")
analyze = sread("scripts/analyze_site.py")
if re.search(r"^(import|from)\s+playwright", analyze, re.M):
    errors.append("scripts/analyze_site.py: playwright must be imported lazily inside capture()")
if re.search(r"^(import|from)\s+playwright", sread("scripts/check_site.py"), re.M):
    errors.append("scripts/check_site.py: playwright must be imported lazily inside main()")
if not (ROOT / ".github/workflows/skill-checks.yml").is_file():
    errors.append("Missing GitHub Actions regression workflow")

# Packaging: the marketplace names the plugin, the plugin holds the skill, and an install delivers only the plugin
# folder, so nothing the skill links to may sit outside it.
def load_json(path: str) -> dict:
    try:
        return json.loads(read(path) or "{}")
    except json.JSONDecodeError as exc:
        errors.append(f"{path}: invalid JSON: {exc}")
        return {}


market = load_json(".claude-plugin/marketplace.json")
entries = [p for p in market.get("plugins", []) if p.get("name") == "world-class-website-design"]
if not market.get("owner", {}).get("name") or len(entries) != 1:
    errors.append(".claude-plugin/marketplace.json: needs an owner and exactly one world-class-website-design entry")
elif entries[0].get("source") != f"./{PLUGIN_REL}":
    errors.append(f".claude-plugin/marketplace.json: the plugin source must be ./{PLUGIN_REL}")
manifest = load_json(f"{PLUGIN_REL}/.claude-plugin/plugin.json")
if manifest.get("name") != "world-class-website-design":
    errors.append(f"{PLUGIN_REL}/.claude-plugin/plugin.json: name must be world-class-website-design")
if "version" in manifest or any("version" in e for e in entries):
    errors.append("Plugin manifests: leave out version, so installs follow commits; a version pins users until it changes")
if not (ROOT / PLUGIN_REL / "skills" / "index.json").is_file():
    errors.append(f"Missing {PLUGIN_REL}/skills/index.json (the OpenCode catalog): run python3 tools/build_catalog.py")
stub = read("SKILL.md")
require("Legacy SKILL.md stub", stub, [f"{SKILL_REL}/SKILL.md", "--marketplace ibaurr/world-class-website-design"])
if not re.match(r"\A---\nname: world-class-website-design\ndescription: .+\n---\n", stub):
    errors.append("SKILL.md (legacy stub): invalid or missing Agent Skills frontmatter")

LINK = re.compile(r"\]\(([^)\s]+)\)")
for doc in sorted(SKILL_DIR.rglob("*.md")):
    for target in LINK.findall(doc.read_text(encoding="utf-8")):
        if re.match(r"[a-z][a-z0-9+.-]*:|#", target):
            continue
        dest = (doc.parent / target.split("#")[0]).resolve()
        if SKILL_DIR.resolve() not in (dest, *dest.parents) or not dest.exists():
            errors.append(f"{doc.relative_to(ROOT).as_posix()}: link {target} does not resolve inside the installed skill folder")

if errors:
    print("Skill contract check FAILED:")
    for error in errors:
        print(f" - {error}")
    sys.exit(1)

print("Skill contract check PASSED: metadata, references, and guidance present.")
