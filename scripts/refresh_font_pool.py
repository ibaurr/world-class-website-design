#!/usr/bin/env python3
"""Verify the curated type directions against Google Fonts and write scripts/data/font-pool.json and popular-fonts.json.

The curated list (scripts/data/font-pairs-source.json) names families and says what they feel like. That is
judgement. This script adds the facts, from two public sources, so nobody has to trust a name from memory:

  * Google Fonts' own metadata (https://fonts.google.com/metadata/fonts): that the family exists, its
    category, which scripts it covers, its weights and axes, and its popularity rank.
  * The google/fonts repository: which license directory the family lives in (ofl, apache, or ufl).

popular-fonts.json holds the 150 most popular families with their ranks, for evals/convergence.py.

It refuses to write a pool that names a family that does not exist, has no license directory, or claims
Arabic without covering it. `common` marks families ranked in the most popular hundred, which scripts/diverge.py
leaves out unless asked, because those are the faces generated sites converge on.

Usage:
    python3 scripts/refresh_font_pool.py            # fetch, verify, rewrite font-pool.json
    python3 scripts/refresh_font_pool.py --check    # exit 1 if the checked-in pool no longer matches Google Fonts

Needs network access. Set GITHUB_TOKEN to raise the GitHub API rate limit (it needs four calls).
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
import urllib.request
from datetime import date
from pathlib import Path

DATA = Path(__file__).resolve().parent / "data"
SOURCE = DATA / "font-pairs-source.json"
POOL = DATA / "font-pool.json"
POPULAR = DATA / "popular-fonts.json"
POPULAR_COUNT = 150  # the tier builds converge on sits below the very top, so keep more than COMMON_RANK
METADATA_URL = "https://fonts.google.com/metadata/fonts"
TREE_URL = "https://api.github.com/repos/google/fonts/git/trees/{ref}"
LICENSE_DIRS = ("ofl", "apache", "ufl")
COMMON_RANK = 100
REQUIRED_PAIR_KEYS = ("id", "display", "text", "feel", "suits")


class PoolError(Exception):
    pass


def normalize(name: str) -> str:
    """Google Fonts directory names are the family name lower-cased with everything but letters and digits removed."""
    return re.sub(r"[^a-z0-9]", "", name.lower())


# --------------------------------------------------------------------------
# Pure logic: no network, unit-tested.
# --------------------------------------------------------------------------
def rank_families(families: list[dict]) -> dict[str, int]:
    """1 is the most popular of the whole catalogue."""
    ordered = sorted(families, key=lambda f: f["popularity"])
    return {f["family"]: i + 1 for i, f in enumerate(ordered)}


def describe(family: str, by_name: dict, ranks: dict, license_by_dir: dict) -> dict:
    meta = by_name.get(family)
    if meta is None:
        raise PoolError(f"{family!r} is not in the Google Fonts catalogue")
    directory = license_by_dir.get(normalize(family))
    if directory is None:
        raise PoolError(f"{family!r} has no directory in the google/fonts repository, so its license is unknown")
    variants = sorted((meta.get("fonts") or {}).keys())
    axes = [a["tag"] for a in meta.get("axes", [])]
    return {
        "family": family,
        "category": meta["category"],
        "rank": ranks[family],
        "common": ranks[family] <= COMMON_RANK,
        "license_dir": directory,
        "subsets": [s for s in meta.get("subsets", []) if s != "menu"],
        "axes": axes,
        "variable": bool(axes),
        "variants": variants,
        "has_italic": any(v.endswith("i") for v in variants),
    }


def build_pool(source: dict, metadata: dict, license_by_dir: dict, today: str | None = None) -> dict:
    families = metadata["familyMetadataList"]
    by_name, ranks = {f["family"]: f for f in families}, rank_families(families)
    cache: dict[str, dict] = {}

    def info(name: str) -> dict:
        if name not in cache:
            cache[name] = describe(name, by_name, ranks, license_by_dir)
        return cache[name]

    seen, pairs = set(), []
    for raw in source["pairs"]:
        missing = [k for k in REQUIRED_PAIR_KEYS if k not in raw]
        if missing:
            raise PoolError(f"pair {raw.get('id', raw)!r} is missing {missing}")
        if raw["id"] in seen:
            raise PoolError(f"duplicate pair id {raw['id']!r}")
        seen.add(raw["id"])
        if not raw["feel"]:
            raise PoolError(f"pair {raw['id']!r} has no feel tags")
        display, text = info(raw["display"]), info(raw["text"])
        scripts = raw.get("scripts", ["latin"])
        for face in (display, text):
            for script in scripts:
                if script not in face["subsets"]:
                    raise PoolError(f"pair {raw['id']!r} claims {script!r} but {face['family']!r} does not cover it")
        pairs.append({"id": raw["id"], "display": display, "text": text, "feel": raw["feel"], "suits": raw["suits"],
                      "scripts": scripts, "single_family": raw["display"] == raw["text"],
                      "common": display["common"] or text["common"]})

    return {
        "generated": today or date.today().isoformat(),
        "sources": {"metadata": METADATA_URL, "licenses": "https://github.com/google/fonts (directory names: ofl, apache, ufl)"},
        "common_rank_cutoff": COMMON_RANK,
        "catalogue_size": len(families),
        "pairs": pairs,
        "annotation": [info(name) for name in source.get("annotation", [])],
    }


def build_popular(metadata: dict, count: int = POPULAR_COUNT, today: str | None = None) -> dict:
    """The most popular families with their ranks, so evals/convergence.py can say whether a built site's fonts sit in the
    tier that generated sites converge on, without needing the network or the whole 2.7 MB catalogue."""
    families = metadata["familyMetadataList"]
    ranks = rank_families(families)
    top = sorted(ranks.items(), key=lambda kv: kv[1])[:count]
    return {"generated": today or date.today().isoformat(), "source": METADATA_URL, "catalogue_size": len(families),
            "common_rank_cutoff": COMMON_RANK, "families": [{"family": name, "rank": rank} for name, rank in top]}


def comparable(pool: dict) -> dict:
    """The pool without its date, so --check reports real drift only."""
    return {k: v for k, v in pool.items() if k != "generated"}


# --------------------------------------------------------------------------
# Network.
# --------------------------------------------------------------------------
def _get(url: str) -> bytes:
    headers = {"User-Agent": "font-pool-refresh"}
    if "api.github.com" in url and os.environ.get("GITHUB_TOKEN"):
        headers["Authorization"] = f"Bearer {os.environ['GITHUB_TOKEN']}"
    with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=60) as resp:
        return resp.read()


def fetch_metadata() -> dict:
    raw = _get(METADATA_URL).decode("utf-8")
    return json.loads(raw[raw.index("{"):])  # the endpoint prefixes a guard line


def fetch_license_dirs() -> dict:
    """Map normalized family name to its license directory, from the google/fonts repository."""
    root = json.loads(_get(TREE_URL.format(ref="main")))
    shas = {e["path"]: e["sha"] for e in root["tree"] if e["type"] == "tree"}
    out: dict[str, str] = {}
    for directory in LICENSE_DIRS:
        tree = json.loads(_get(TREE_URL.format(ref=shas[directory])))
        if tree.get("truncated"):
            raise PoolError(f"the {directory} listing was truncated, so the license check would be incomplete")
        for entry in tree["tree"]:
            if entry["type"] == "tree":
                out.setdefault(normalize(entry["path"]), directory)
    return out


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--check", action="store_true", help="do not write; exit 1 if font-pool.json is out of date")
    args = ap.parse_args(argv)
    try:
        metadata = fetch_metadata()
        pool = build_pool(json.loads(SOURCE.read_text(encoding="utf-8")), metadata, fetch_license_dirs())
        popular = build_popular(metadata)
    except PoolError as exc:
        sys.exit(f"error: {exc}")
    if args.check:
        stale = [name for name, path, fresh in (("font-pool.json", POOL, pool), ("popular-fonts.json", POPULAR, popular))
                 if not path.is_file() or comparable(json.loads(path.read_text(encoding="utf-8"))) != comparable(fresh)]
        if stale:
            print(f"{', '.join(stale)} no longer match Google Fonts. Run scripts/refresh_font_pool.py and review the diff.")
            return 1
        print("font-pool.json and popular-fonts.json match Google Fonts.")
        return 0
    POPULAR.write_text(json.dumps(popular, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    POOL.write_text(json.dumps(pool, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    uncommon = sum(not p["common"] for p in pool["pairs"])
    print(f"Wrote {POPULAR} ({len(popular['families'])} families).")
    print(f"Wrote {POOL}: {len(pool['pairs'])} pairs ({uncommon} clear of the {COMMON_RANK} most popular families), "
          f"{len(pool['annotation'])} annotation faces.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
