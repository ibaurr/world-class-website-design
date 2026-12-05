#!/usr/bin/env python3
"""Write the skill catalog that OpenCode installs the skill from.

OpenCode does not install Claude Code or Codex plugins, but it loads skills from an HTTP catalog: a base URL holding
an index.json that lists each skill's files, which it then fetches from <base>/<skill name>/<file>. The plugin's
skills/ folder is laid out that way, so GitHub's raw URL for it is a catalog:

    https://raw.githubusercontent.com/ibaurr/world-class-website-design/main/plugins/world-class-website-design/skills/

OpenCode refreshes its copy only when the entry's version changes, so the version is a hash of the files: of their
git blob ids, so it is the same on every platform whatever the checkout does to line endings. It lists the files git
tracks, so stage a new file before running this.

Usage:
    python3 tools/build_catalog.py            # rewrite index.json
    python3 tools/build_catalog.py --check    # exit 1 if index.json does not match the tracked files
"""
from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
SKILLS_REL = "plugins/world-class-website-design/skills"
INDEX = REPO / SKILLS_REL / "index.json"


def tracked(skills_rel: str = SKILLS_REL, repo: Path = REPO) -> dict[str, list[tuple[str, str]]]:
    """Every skill folder under skills_rel, with (path inside the skill, blob id) for each file git tracks there."""
    out = subprocess.run(["git", "ls-files", "-s", "-z", "--", skills_rel], cwd=repo, check=True,
                         capture_output=True).stdout.decode("utf-8")
    skills: dict[str, list[tuple[str, str]]] = {}
    for record in filter(None, out.split("\0")):
        meta, path = record.split("\t", 1)
        rel = path[len(skills_rel) + 1:]
        if "/" not in rel:  # index.json itself, beside the skill folders
            continue
        name, inner = rel.split("/", 1)
        skills.setdefault(name, []).append((inner, meta.split()[1]))
    return skills


def build(skills: dict[str, list[tuple[str, str]]]) -> dict:
    entries = []
    for name in sorted(skills):
        files = sorted(skills[name])
        if "SKILL.md" not in {f for f, _ in files}:
            raise SystemExit(f"{SKILLS_REL}/{name} has no SKILL.md")
        digest = hashlib.sha256("".join(f"{f} {blob}\n" for f, blob in files).encode()).hexdigest()[:12]
        entries.append({"name": name, "version": digest, "files": [f for f, _ in files]})
    return {"skills": entries}


def render(catalog: dict) -> str:
    return json.dumps(catalog, indent=2) + "\n"


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--check", action="store_true", help="fail if index.json is out of date instead of writing it")
    args = ap.parse_args(argv)
    text = render(build(tracked()))
    if args.check:
        current = INDEX.read_text(encoding="utf-8") if INDEX.is_file() else ""
        if json.loads(current or "{}") != json.loads(text):
            print(f"{INDEX.relative_to(REPO).as_posix()} is out of date: run python3 tools/build_catalog.py and commit it.")
            return 1
        print("Skill catalog matches the tracked files.")
        return 0
    INDEX.write_text(text, encoding="utf-8", newline="\n")
    print(f"Wrote {INDEX.relative_to(REPO).as_posix()}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
