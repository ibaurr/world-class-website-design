#!/usr/bin/env python3
"""Deal distinct creative directions, to break the habit of reaching for the same defaults.

A model asked to "be original" tends to give the same answer with a new justification. In the pilot, two builds
of one brief chose the same fonts, the same peach accent on a cream or dark ground, and the same section
sequence. People get out of a rut by being handed something they did not choose. This script does that: it
deals N different directions from verified data, using a seeded random generator, so the draw does not come
from the model's own habits.

Each direction is three constraints to react to, not a design:

  * Type: a display and text pairing from scripts/data/font-pool.json, which holds only families verified
    against Google Fonts (see scripts/refresh_font_pool.py). Families ranked in the most popular hundred are left
    out unless you pass --allow-common.
  * Colour: a palette computed in OKLCH, so contrast is checked in code: ink at 12:1 or better on the ground,
    muted ink and the accent at 4.5:1 or better, strong lines at 3:1 or better. The accent avoids the two hue
    bands generated sites default to (peach and orange, indigo and violet).
  * Composition: a hero and a section pattern for each kind of content, from references/composition.md. No two
    neighbouring sections share a pattern, and a pattern that needs images, notes, a second language, or an object is
    dealt only when you say the project has one.

The seed also assigns one of the directions. Build that one. Given a choice of three, builds kept choosing by the
model's own taste and converged again (Plan B: one display face in 4 of 9 builds), so the choice is taken from the
seed too. Override the assignment, whole or one axis of it, only with a written reason that names what in the brief
it fails: the content, the audience, the scripts, or accessibility. "I prefer" is not a reason. A direction is good
only if it fits the brand, the audience, and the content, and still meets the accessibility floor.

The seed is not the builder's to choose either. Each draw is appended to a log (deals.jsonl in the current folder, or
--log), and --seed is refused unless it repeats a seed already in that log: in Plan C two builders passed seeds of
their own, and nothing showed whether they had tried others first. The brief and the final report quote the log.

Usage:
    python3 <skill>/scripts/diverge.py --sections list,narrative,facts,cta,footer
    python3 <skill>/scripts/diverge.py --tone calm,literary --n 3
    python3 <skill>/scripts/diverge.py --scripts latin,arabic --has two-sides --json
    python3 <skill>/scripts/diverge.py --seed 1234567          # repeat a draw that is already in deals.jsonl
"""
from __future__ import annotations

import argparse
import json
import math
import random
import secrets
import sys
from datetime import datetime, timezone
from pathlib import Path

DATA = Path(__file__).resolve().parent / "data"
POOL = DATA / "font-pool.json"
PATTERNS = DATA / "composition-patterns.json"

# Hue bands that generated sites default to, in OKLCH degrees. Never dealt unless --allow-common.
DEFAULT_ACCENT_BANDS = ((15, 80, "peach, terracotta, and orange"), (262, 308, "indigo and violet"))
# Accent hue families (name, centre hue). Every centre lies outside the default bands.
# Dealt only with --allow-common: the hues generated sites default to.
DEFAULT_FAMILIES = (("peach", 52), ("terracotta", 38), ("indigo", 272), ("violet", 288))
HUE_FAMILIES = (("rose", 3), ("magenta", 340), ("saffron", 95), ("lime", 125), ("signal green", 148),
                ("teal", 190), ("cyan", 215), ("azure", 242))
HUE_JITTER = 8  # degrees either side of a family's centre
CHROMA_LEVELS = {"muted": 0.07, "vivid": 0.17}
GROUNDS = {  # name: (hue, chroma) for the page background; chroma 0.004 is effectively grey
    "neutral": (None, 0.004), "warm paper": (85, 0.016), "cool paper": (245, 0.010), "tinted": ("accent", 0.028)}
FLOORS = {"ink": 12.0, "muted": 4.5, "accent": 4.5, "on_accent": 4.5, "line_strong": 3.0}

# What each tone asks of a palette. Unknown tones add no preference.
TONE_PALETTE = {
    "calm": {"chroma": ["muted"], "ground": ["cool paper", "neutral", "warm paper"]},
    "warm": {"ground": ["warm paper"], "hue": ["teal", "signal green", "rose", "saffron"]},
    "exact": {"ground": ["neutral", "cool paper"], "hue": ["azure", "teal", "cyan"]},
    "loud": {"chroma": ["vivid"], "ground": ["neutral", "tinted"]},
    "literary": {"ground": ["warm paper"], "chroma": ["muted"]},
    "luxe": {"mode": ["dark"], "chroma": ["muted"], "hue": ["saffron", "rose", "teal"]},
    "playful": {"chroma": ["vivid"], "ground": ["tinted", "warm paper"]},
    "technical": {"mode": ["dark"], "hue": ["lime", "cyan", "signal green"]},
    "civic": {"mode": ["light"], "chroma": ["muted"], "hue": ["azure", "teal"]},
    "futuristic": {"mode": ["dark"], "chroma": ["vivid"], "hue": ["cyan", "lime", "azure"]},
    "raw": {"ground": ["neutral"], "chroma": ["vivid"]},
    "craft": {"ground": ["warm paper"], "hue": ["teal", "signal green", "rose"]},
    "classical": {"ground": ["warm paper", "cool paper"], "chroma": ["muted"]},
}
DEFAULT_SECTIONS = "list,narrative,features,cta,footer"
DEFAULT_LOG = Path("deals.jsonl")


class DealError(Exception):
    pass


# --------------------------------------------------------------------------
# Colour: OKLCH to sRGB, contrast, and a palette that meets the floors.
# --------------------------------------------------------------------------
def _encode(c: float) -> float:
    c = max(0.0, c)
    return 12.92 * c if c <= 0.0031308 else 1.055 * c ** (1 / 2.4) - 0.055


def oklch_to_linear(L: float, C: float, h: float) -> tuple[float, float, float]:
    a, b = C * math.cos(math.radians(h)), C * math.sin(math.radians(h))
    l_, m_, s_ = L + 0.3963377774 * a + 0.2158037573 * b, L - 0.1055613458 * a - 0.0638541728 * b, L - 0.0894841775 * a - 1.2914855480 * b
    l, m, s = l_ ** 3, m_ ** 3, s_ ** 3
    return (4.0767416621 * l - 3.3077115913 * m + 0.2309699292 * s,
            -1.2684380046 * l + 2.6097574011 * m - 0.3413193965 * s,
            -0.0041960863 * l - 0.7034186147 * m + 1.7076147010 * s)


def in_gamut(rgb: tuple[float, float, float], eps: float = 1e-4) -> bool:
    return all(-eps <= v <= 1 + eps for v in rgb)


def to_hex(L: float, C: float, h: float) -> tuple[str, float]:
    """Hex colour for an OKLCH value, reducing chroma until it fits sRGB. Returns (hex, chroma actually used)."""
    lo, hi = 0.0, C
    if in_gamut(oklch_to_linear(L, C, h)):
        lo = C
    else:
        for _ in range(24):
            mid = (lo + hi) / 2
            lo, hi = (mid, hi) if in_gamut(oklch_to_linear(L, mid, h)) else (lo, mid)
    r, g, b = (min(1.0, max(0.0, _encode(v))) for v in oklch_to_linear(L, lo, h))
    return "#{:02x}{:02x}{:02x}".format(round(r * 255), round(g * 255), round(b * 255)), lo


def luminance(hex_colour: str) -> float:
    rgb = [int(hex_colour[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    lin = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in rgb]
    return 0.2126 * lin[0] + 0.7152 * lin[1] + 0.0722 * lin[2]


def contrast(a: str, b: str) -> float:
    la, lb = luminance(a), luminance(b)
    hi, lo = max(la, lb), min(la, lb)
    return (hi + 0.05) / (lo + 0.05)


def solve_lightness(hue: float, chroma: float, against: list[str], floor: float, start: float, step: float) -> tuple[str, float]:
    """Walk lightness from `start` in `step` increments until the colour meets `floor` against every colour in `against`."""
    L = start
    for _ in range(200):
        value, used = to_hex(L, chroma, hue)
        if all(contrast(value, other) >= floor for other in against):
            return value, used
        L += step
        if not 0.0 <= L <= 1.0:
            break
    raise DealError(f"no lightness reaches {floor}:1 against {against} at hue {hue}")


def default_band(hue: float) -> str | None:
    for lo, hi, name in DEFAULT_ACCENT_BANDS:
        if lo <= hue % 360 <= hi:
            return name
    return None


def make_palette(mode: str, accent_hue: float, chroma_level: str, ground: str) -> dict:
    """A palette whose contrast is computed, not hoped for. Raises DealError if a floor cannot be met."""
    if mode == "light" and 80 <= accent_hue <= 135:
        raise DealError("a yellow or lime accent cannot reach 4.5:1 on a light ground without turning olive")
    g_hue, g_chroma = GROUNDS[ground]
    g_hue = accent_hue if g_hue == "accent" else (g_hue if g_hue is not None else 90)
    dark = mode == "dark"
    bg, _ = to_hex(0.17 if dark else 0.965, g_chroma, g_hue)
    surface, _ = to_hex(0.22 if dark else 0.985, g_chroma, g_hue)
    ink_tint = min(0.03, g_chroma + 0.01)
    step = 0.01 if dark else -0.01
    ink, _ = solve_lightness(g_hue, ink_tint, [bg, surface], FLOORS["ink"], 0.80 if dark else 0.30, step)
    muted, _ = solve_lightness(g_hue, ink_tint, [bg, surface], FLOORS["muted"], 0.55 if dark else 0.55, step)
    line, _ = solve_lightness(g_hue, g_chroma, [bg], 1.35, 0.30 if dark else 0.88, 0.01 if dark else -0.01)
    line_strong, _ = solve_lightness(g_hue, g_chroma, [bg, surface], FLOORS["line_strong"], 0.45 if dark else 0.70, 0.01 if dark else -0.01)
    accent, used = solve_lightness(accent_hue, CHROMA_LEVELS[chroma_level], [bg, surface], FLOORS["accent"],
                                   0.60 if dark else 0.58, 0.01 if dark else -0.01)
    if used < 0.7 * CHROMA_LEVELS[chroma_level]:
        raise DealError("the accent would lose most of its colour at this contrast")
    on_accent = max(("#000000", "#ffffff"), key=lambda c: contrast(c, accent))
    return {
        "mode": mode, "ground": ground, "chroma_level": chroma_level, "accent_hue": round(accent_hue, 1),
        "accent_chroma_used": round(used, 3),
        "roles": {"bg": bg, "surface": surface, "ink": ink, "ink-muted": muted, "line": line,
                  "line-strong": line_strong, "accent": accent, "on-accent": on_accent},
        "contrast": {"ink on bg": round(contrast(ink, bg), 2), "muted on bg": round(contrast(muted, bg), 2),
                     "muted on surface": round(contrast(muted, surface), 2), "accent on bg": round(contrast(accent, bg), 2),
                     "on-accent on accent": round(contrast(on_accent, accent), 2),
                     "strong line on bg": round(contrast(line_strong, bg), 2)},
    }


# --------------------------------------------------------------------------
# Dealing.
# --------------------------------------------------------------------------
def load_data() -> tuple[dict, dict]:
    return json.loads(POOL.read_text(encoding="utf-8")), json.loads(PATTERNS.read_text(encoding="utf-8"))


def endorsement(tones: list[str], key: str, option: str) -> int:
    """How many of the requested tones ask for this palette option."""
    return sum(option in TONE_PALETTE.get(t, {}).get(key, []) for t in tones)


def weighted_choice(rng: random.Random, items: list, weights: list[float]):
    return rng.choices(items, weights=weights, k=1)[0]


def pick_pairs(rng: random.Random, pool: dict, n: int, tones: list[str], scripts: list[str], allow_common: bool) -> tuple[list[dict], list[str]]:
    """Deal n pairings. Tones are a preference: a pairing that matches more of them is likelier, never certain."""
    notes = []
    wants_non_latin = any(s != "latin" for s in scripts)
    pairs = [p for p in pool["pairs"]
             if set(scripts) <= set(p["scripts"])
             and (wants_non_latin or p["scripts"] == ["latin"])  # an Arabic-first pairing is dealt only when Arabic is asked for
             and (allow_common or not p["common"])]
    if not pairs:
        raise DealError(f"no type pairing covers {scripts}")

    def score(p: dict) -> int:
        return len(set(p["feel"]) & set(tones))

    if tones:
        matched = [p for p in pairs if score(p) > 0]
        if len(matched) < n:
            notes.append(f"Only {len(matched)} pairing(s) match the tones {tones}; the rest are dealt from the whole pool.")
    chosen: list[dict] = []
    remaining = pairs[:]
    while remaining and len(chosen) < n:
        used_primary = {c["feel"][0] for c in chosen}
        used_display = {c["display"]["family"] for c in chosen}
        pool_now = [p for p in remaining if p["display"]["family"] not in used_display]
        varied = [p for p in pool_now if p["feel"][0] not in used_primary]
        candidates = varied or pool_now
        if not candidates:
            break
        if tones and any(score(p) > 0 for p in candidates):
            weights = [1 + 3 * score(p) for p in candidates]  # a match is likelier; a miss stays possible, so a few matches cannot take every deal
        else:
            weights = [1] * len(candidates)
        pick = weighted_choice(rng, candidates, weights)
        chosen.append(pick)
        remaining.remove(pick)
    if len(chosen) < n:
        notes.append(f"Only {len(chosen)} distinct pairing(s) are available for these constraints.")
    return chosen, notes


def pick_palettes(rng: random.Random, n: int, tones: list[str], allow_common: bool) -> list[dict]:
    """Deal n palettes that differ in hue family and in mode-and-ground, not only in accent colour."""
    families = list(HUE_FAMILIES) + (list(DEFAULT_FAMILIES) if allow_common else [])
    combos = [(m, g) for m in ("light", "dark") for g in GROUNDS]
    palettes, used_hue, used_combo, attempts = [], set(), set(), 0
    while len(palettes) < n and attempts < 600:
        attempts += 1
        fam_options = [f for f in families if f[0] not in used_hue] or families
        fam = weighted_choice(rng, fam_options, [1 + 2 * endorsement(tones, "hue", f[0]) for f in fam_options])
        hue = (fam[1] + rng.uniform(-HUE_JITTER, HUE_JITTER)) % 360  # ordinary families stay clear of the default bands by construction
        fresh = [c for c in combos if c not in used_combo] or combos
        combo = weighted_choice(rng, fresh, [1 + 2 * (endorsement(tones, "mode", c[0]) + endorsement(tones, "ground", c[1])) for c in fresh])
        levels = list(CHROMA_LEVELS)
        level = weighted_choice(rng, levels, [1 + 2 * endorsement(tones, "chroma", lv) for lv in levels])
        try:
            palette = make_palette(combo[0], hue, level, combo[1])
        except DealError:
            continue  # this hue cannot be made to work with this mode and chroma; deal again
        palette["hue_family"] = fam[0]
        palettes.append(palette)
        used_hue.add(fam[0])
        used_combo.add(combo)
    if len(palettes) < n:
        raise DealError("could not build enough distinct palettes")
    return palettes


def pick_layout(rng: random.Random, patterns: dict, sections: list[str], has: set[str], taken_heroes: set[str],
                taken_sections: set[str]) -> dict:
    """A hero and one pattern per section, with no neighbours sharing a pattern.

    Searches with backtracking, so a draw that paints itself into a corner (the only pattern for a kind was just
    used by the section before it) is undone instead of failing. When a repeat really is unavoidable, because one
    pattern is the only fit for two neighbouring kinds, it is allowed and reported.
    """
    ok = lambda p: set(p["needs"]) <= has  # noqa: E731
    heroes = [p for p in patterns["patterns"] if p["kind"] == "hero" and ok(p)]
    fresh = [p for p in heroes if p["id"] not in taken_heroes] or heroes
    hero = rng.choice(fresh)
    section_patterns = [p for p in patterns["patterns"] if p["kind"] == "section" and ok(p)]
    for kind in sections:
        if not any(kind in p["suits"] for p in section_patterns):
            raise DealError(f"no pattern suits a {kind!r} section for a project that has {sorted(has) or 'none of the optional assets'}")

    def search(i: int, previous: str, plan: list, allow_repeat: bool):
        if i == len(sections):
            return plan
        in_plan = {x["pattern"]["id"] for x in plan}
        candidates = [p for p in section_patterns if sections[i] in p["suits"] and (allow_repeat or p["id"] != previous)]
        rng.shuffle(candidates)
        candidates.sort(key=lambda p: p["id"] in taken_sections or p["id"] in in_plan)  # unused patterns first; stable
        for choice in candidates:
            found = search(i + 1, choice["id"], plan + [{"kind": sections[i], "pattern": choice}], allow_repeat)
            if found:
                return found
        return None

    plan = search(0, hero["id"], [], False)
    notes = []
    if plan is None:
        plan = search(0, hero["id"], [], True)
        notes.append("Two neighbouring sections share a pattern because only one pattern fits both kinds of content. "
                     "Consider merging them or changing one section's kind.")
    return {"hero": hero, "sections": plan, "notes": notes}


def deal(seed: int, n: int = 3, tones: list[str] | None = None, scripts: list[str] | None = None, sections: list[str] | None = None,
         has: set[str] | None = None, allow_common: bool = False) -> dict:
    pool, patterns = load_data()
    tones, scripts, has = tones or [], scripts or ["latin"], has or set()
    sections = sections or DEFAULT_SECTIONS.split(",")
    unknown_kinds = [s for s in sections if s not in patterns["content_kinds"]]
    if unknown_kinds:
        raise DealError(f"unknown section kind(s) {unknown_kinds}; choose from {patterns['content_kinds']}")
    unknown_has = sorted(has - set(patterns["needs_vocabulary"]))
    if unknown_has:
        raise DealError(f"unknown --has value(s) {unknown_has}; choose from {patterns['needs_vocabulary']}")
    rng = random.Random(seed)
    pairs, notes = pick_pairs(rng, pool, n, tones, scripts, allow_common)
    palettes = pick_palettes(rng, len(pairs), tones, allow_common)
    directions, heroes, used = [], set(), set()
    for pair, palette in zip(pairs, palettes):
        layout = pick_layout(rng, patterns, sections, has, heroes, used)
        notes += [n for n in layout["notes"] if n not in notes]
        heroes.add(layout["hero"]["id"])
        used |= {s["pattern"]["id"] for s in layout["sections"]}
        directions.append({"pair": pair, "palette": palette, "layout": layout})
    # Drawn last, so the directions a seed deals are the same as before assignment existed.
    assigned = rng.randrange(len(directions))
    unknown_tones = [t for t in tones if t not in TONE_PALETTE and not any(t in p["feel"] for p in pool["pairs"])]
    if unknown_tones:
        notes.append(f"Tone(s) {unknown_tones} are not in the pool's vocabulary and had no effect.")
    return {"seed": seed, "tones": tones, "scripts": scripts, "sections": sections, "has": sorted(has),
            "allow_common": allow_common, "directions": directions, "assigned": assigned, "notes": notes,
            "common_fonts": sorted({f["family"] for p in pool["pairs"] for f in (p["display"], p["text"]) if f["common"]}),
            "cutoff": pool["common_rank_cutoff"], "catalogue_size": pool["catalogue_size"]}


# --------------------------------------------------------------------------
# The draw log.
# --------------------------------------------------------------------------
def read_log(path: Path) -> list[dict]:
    """Every draw recorded in the log, oldest first. A missing log has none."""
    if not path.exists():
        return []
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def log_entry(result: dict, draw: int, seed_given: bool) -> dict:
    """One line of the log: enough to repeat the draw and to see what it dealt."""
    return {"draw": draw, "time": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), "seed": result["seed"],
            "repeat": seed_given, "n": len(result["directions"]), "tones": result["tones"], "scripts": result["scripts"],
            "sections": result["sections"], "has": result["has"], "allow_common": result["allow_common"],
            "assigned": chr(65 + result["assigned"]),
            "directions": [f"{d['pair']['display']['family']} / {d['pair']['text']['family']}, {d['palette']['mode']} "
                           f"{d['palette']['hue_family']}, {d['layout']['hero']['id']}" for d in result["directions"]]}


def append_log(path: Path, entry: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8", newline="\n") as fh:
        fh.write(json.dumps(entry, ensure_ascii=False) + "\n")


# --------------------------------------------------------------------------
# Output.
# --------------------------------------------------------------------------
def anchor(pattern: dict) -> str:
    return "composition.md#" + f"{pattern['name']} (`{pattern['id']}`)".lower().replace("(", "").replace(")", "").replace("`", "").replace(" ", "-")


def render_markdown(result: dict) -> str:
    chosen = chr(65 + result["assigned"])
    out = [f"# Dealt directions (seed {result['seed']})", "",
           f"**Build Direction {chosen}.** The seed assigned it, so the choice does not come from your own taste. Make it "
           "fit the concept: the type, colour, and composition are constraints to design with, not a finished design. "
           "Override it, whole or one axis of it (type, colour, or composition), only if it fails something the brief "
           "states, such as the content, the audience, the scripts, or accessibility, and write that reason in the brief. "
           "\"I prefer\" or \"it fits the mood better\" is not a reason. Then take the same axis from the next direction in "
           "order (after the last, the first), not the one you like best.", ""]
    if result["tones"]:
        out += [f"Tones asked for: {', '.join(result['tones'])}.", ""]
    out += [f"Scripts: {', '.join(result['scripts'])}. Section kinds, in order: {', '.join(result['sections'])}. "
            f"Assets the project has: {', '.join(result['has']) or 'none of the optional ones (images, notes, a second language, a hero object)'}.", ""]
    for note in result["notes"]:
        out += [f"> Note: {note}", ""]
    if result.get("log"):
        out += [f"Draw {result['draw']}, recorded in `{result['log']}`. Quote every draw in that file in the brief and the "
                "final report, re-deals included.", ""]
    size = result["catalogue_size"]
    for i, d in enumerate(result["directions"]):
        name, pair, pal, lay = chr(65 + i), d["pair"], d["palette"], d["layout"]
        disp, text = pair["display"], pair["text"]
        faces = f"**{disp['family']}** alone" if pair["single_family"] else f"**{disp['family']}** (display) with **{text['family']}** (text)"
        r = pal["roles"]
        out += [f"## Direction {name}" + (" (assigned)" if i == result["assigned"] else ""), "",
                f"**Type.** {faces}. Feels: {', '.join(pair['feel'])}. Suits: {pair['suits']}. "
                f"Popularity rank {disp['rank']}" + ("" if pair["single_family"] else f" and {text['rank']}") + f" of {size}; license directory `{disp['license_dir']}` in google/fonts"
                + ". Confirm the license on each family's page before shipping, and check glyph coverage for your content.", "",
                f"**Colour.** {pal['mode'].capitalize()} mode, {pal['hue_family']} accent ({pal['chroma_level']}), "
                f"{pal['ground'].replace(' paper', '-tinted') if pal['mode'] == 'dark' else pal['ground']} ground. Contrast computed: "
                + ", ".join(f"{k} {v}:1" for k, v in pal["contrast"].items()) + ".", "",
                "```css", ":root {"] + [f"  --color-{role}: {value};" for role, value in r.items()] + ["}", "```", "",
                f"**Hero.** {lay['hero']['name']}: {lay['hero']['summary']} Skeleton: [`{lay['hero']['id']}`]({anchor(lay['hero'])}).", "",
                "**Sections.**", ""]
        out += [f"{j}. {s['kind']}: {s['pattern']['name']} (`{s['pattern']['id']}`): {s['pattern']['summary']}" for j, s in enumerate(lay["sections"], 1)]
        distinct = len({s["pattern"]["id"] for s in lay["sections"]} | {lay["hero"]["id"]})
        out += ["", f"**What this does differently from the default.** {distinct} different compositions on the page, no card grid by default, "
                f"the accent is {pal['hue_family']} rather than the peach or violet that generated sites default to, and "
                f"the type is {'outside' if not pair['common'] else 'inside'} the {result['cutoff']} most popular families.", ""]
    out += ["## Obvious defaults to rule out", "",
            f"Write down, before choosing, the answer you would have reached for without this list. In the pilot, two independent builds of the same "
            f"brief chose the same display face (Fraunces, rank 61 of {size}), the same sans (Instrument Sans, rank 86), the same handwritten accent "
            f"(Caveat, rank 83), a warm cream or dark ground with a peach accent, and the same section sequence: hero, work, studio, contact, footer. "
            f"If your choice matches that, or matches any of the {len(result['common_fonts'])} common-tier families in the pool "
            f"({', '.join(result['common_fonts'])}), say what the concept gains from it, or choose again.", "",
            f"Record in the brief: the seed, the directions dealt (one line each), that Direction {chosen} was assigned, any override "
            "and the brief requirement it rests on, and the obvious default you rejected.", ""]
    return "\n".join(out)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--seed", type=int, help="repeat a draw whose seed is already in the log (default: a random seed, "
                    "printed and logged). Not for a first deal: the seed is not yours to choose")
    ap.add_argument("--n", type=int, default=3, help="number of directions (2 to 5, default 3)")
    ap.add_argument("--tone", default="", help="comma-separated feel words, such as calm,literary (see the pool's feel tags)")
    ap.add_argument("--scripts", default="latin", help="comma-separated scripts the type must cover, such as latin,arabic")
    ap.add_argument("--sections", default=DEFAULT_SECTIONS, help="ordered content kinds after the hero (default: %(default)s)")
    ap.add_argument("--has", default="", help="optional assets the project really has: object, images, notes, two-sides")
    ap.add_argument("--allow-common", action="store_true", help="include common-tier fonts and the default accent hue bands")
    ap.add_argument("--json", action="store_true", help="print JSON instead of Markdown")
    ap.add_argument("--log", type=Path, default=DEFAULT_LOG, help="where every draw is appended (default: ./%(default)s)")
    ap.add_argument("--no-log", action="store_true", help="do not log, and allow any --seed (for documentation and tests, "
                    "not for a project)")
    args = ap.parse_args(argv)
    if not 2 <= args.n <= 5:
        ap.error("--n must be between 2 and 5")
    split = lambda s: [x.strip() for x in s.split(",") if x.strip()]  # noqa: E731
    try:
        logged = [] if args.no_log else read_log(args.log)
    except (OSError, json.JSONDecodeError) as exc:
        sys.exit(f"error: cannot read the draw log {args.log}: {exc}")
    if args.seed is not None and not args.no_log and args.seed not in {e.get("seed") for e in logged}:
        sys.exit(f"error: --seed repeats a draw already in {args.log}, and {args.seed} is not there. Leave --seed out on a "
                 "first deal: a seed you choose is a choice by taste, and the point of the deal is that it is not.")
    seed = args.seed if args.seed is not None else secrets.randbelow(2 ** 31)
    try:
        result = deal(seed, args.n, split(args.tone), split(args.scripts), split(args.sections), set(split(args.has)), args.allow_common)
    except DealError as exc:
        sys.exit(f"error: {exc}")
    if not args.no_log:
        result["draw"], result["log"] = len(logged) + 1, args.log.as_posix()
        append_log(args.log, log_entry(result, result["draw"], args.seed is not None))
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    print(json.dumps(result, indent=2) if args.json else render_markdown(result))
    return 0


if __name__ == "__main__":
    sys.exit(main())
