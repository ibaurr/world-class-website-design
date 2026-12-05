"""Where the shipped skill lives in this repository.

The skill is packaged as a plugin, and only the plugin folder is installed, so the checker and the dealer that
SKILL.md tells a builder to run live in the skill's own scripts/ folder. The eval tooling imports them from there:
importing this module puts that folder on sys.path.
"""
from __future__ import annotations

import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
SKILL_NAME = "world-class-website-design"
PLUGIN_REL = f"plugins/{SKILL_NAME}"
SKILL_REL = f"{PLUGIN_REL}/skills/{SKILL_NAME}"
SKILL = REPO / SKILL_REL
SCRIPTS = SKILL / "scripts"

if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))
