#!/usr/bin/env python3
"""Measure how much a set of built websites resemble each other, without a judge.

The pilot found that two independent builds of one brief chose the same fonts, the same peach accent, and the same
page structure. Whether the skill changes that is a question about *similarity between builds*, and similarity can
be measured directly. This script renders each site in a real browser, records a fingerprint, and compares the
fingerprints within and across conditions.

A fingerprint has three parts:

  * Type: the display family (the largest text on the page), the text family (the most text at body size), and
    whether each sits in the popular tier (scripts/data/popular-fonts.json).
  * Colour: the ground (the page's dominant background, light or dark) and the accent (the most prominent saturated
    colour, as an OKLCH hue), and whether that hue falls in the bands generated sites default to.
  * Structure: an ordered list of tokens, one per section, such as "hero:stack" or "section:grid3" or "section:rows",
    taken from how each section is actually laid out, compared by edit distance.

From those it reports, per brief and per condition, how concentrated the choices are, and, across conditions,
whether with-skill builds still land on what baseline builds converge on. It also reports, per condition, whether
the same display font was reused on different briefs, which is the clearest sign of mode collapse.

What it is not: a quality score, and not a Creativity score. A set of builds can differ from each other and all be
poor, or resemble each other and all be right. It measures one thing, similarity, on one load at one viewport, with
a classification of layout that is a heuristic. Read the counts, not only the ratios, and treat fewer than three
builds per cell as anecdotal.

Usage:
    python3 evals/convergence.py manifest.json --out evals/out/convergence
    python3 evals/convergence.py --from-fingerprints evals/out/convergence/fingerprints --out evals/out/convergence

manifest.json (paths are relative to the manifest file):
    {"runs": [{"brief": "studio-portfolio", "condition": "baseline",   "run": 1, "site": "runs/baseline-1/site"},
              {"brief": "studio-portfolio", "condition": "with-skill", "run": 1, "site": "runs/skill-1/site"}]}
The same manifest layout blind_copy.py uses also works: a top-level "brief" path supplies a default brief name.

Requires: pip install playwright && python3 -m playwright install chromium (not needed with --from-fingerprints).
"""
from __future__ import annotations

import argparse
import itertools
import json
import math
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from diverge import DEFAULT_ACCENT_BANDS, default_band  # noqa: E402  (one definition of the default hue bands)

POPULAR = ROOT / "scripts" / "data" / "popular-fonts.json"
ACCENT_MIN_CHROMA = 0.04     # OKLCH chroma at or above this counts as a colour, not a neutral
MIN_CELL = 3                 # fewer builds than this per brief and condition is anecdotal
SECTION_CAP = 14
COMPACT_ROW = 0.3            # rows shorter than this fraction of the viewport height make an index, not feature rows
SYSTEM_FAMILIES = {
    "georgia", "arial", "helvetica", "helvetica neue", "times", "times new roman", "courier", "courier new", "verdana",
    "tahoma", "trebuchet ms", "palatino", "garamond", "system-ui", "ui-sans-serif", "ui-serif", "ui-monospace",
    "ui-rounded", "-apple-system", "blinkmacsystemfont", "segoe ui", "sans-serif", "serif", "monospace", "cursive",
    "fantasy", "menlo", "consolas", "monaco", "sf pro", "sf pro text", "sf pro display",
    # Bundled with macOS, iOS, or Windows and common in system serif and mono stacks. Iowan Old Style was reported as
    # "other" in the Plan A batch, which made a system-font stack look like a deliberate choice.
    "iowan old style", "charter", "bitstream charter", "cambria", "constantia", "calibri", "candara", "corbel",
    "sitka text", "baskerville", "hoefler text", "palatino linotype", "book antiqua", "avenir", "avenir next",
    "optima", "gill sans", "lucida grande", "sf mono", "cascadia code", "cascadia mono", "lucida console",
    "andale mono", "segoe ui variable",
}

# --------------------------------------------------------------------------
# In-page measurement. Runs in the browser and returns plain JSON.
# --------------------------------------------------------------------------
FINGERPRINT_JS = r"""
() => {
  const vw = window.innerWidth, vh = window.innerHeight;
  const docH = Math.max(document.documentElement.scrollHeight, vh);
  const SKIP = new Set(['SCRIPT', 'STYLE', 'NOSCRIPT', 'TEMPLATE', 'LINK', 'META', 'HEAD']);
  const rgbOf = (c) => {
    const m = c.match(/rgba?\(([^)]+)\)/);
    if (!m) return null;
    const p = m[1].split(/[ ,\/]+/).filter(Boolean).map(Number);
    if (p.length >= 4 && p[3] < 0.05) return null;
    return [Math.round(p[0]), Math.round(p[1]), Math.round(p[2])];
  };
  const hex = (rgb) => '#' + rgb.map((n) => n.toString(16).padStart(2, '0')).join('');
  // Computed opacity does not inherit, so an element inside an invisible parent reports opacity 1. Multiply up the tree:
  // content a visitor cannot see (not yet revealed, or never shown) must not count as part of the design.
  const effOpacity = new Map();
  const opacityOf = (el) => {
    if (effOpacity.has(el)) return effOpacity.get(el);
    const v = (el.parentElement ? opacityOf(el.parentElement) : 1) * parseFloat(getComputedStyle(el).opacity);
    effOpacity.set(el, v);
    return v;
  };
  const shown = (el, cs) => cs.display !== 'none' && cs.visibility !== 'hidden' && opacityOf(el) > 0.05;

  const colors = {}, families = {};
  const add = (rgb, area) => { if (rgb && area > 0) { const k = hex(rgb); colors[k] = (colors[k] || 0) + area; } };
  let largest = { size: 0, family: null }, bodyChars = {};

  for (const el of document.querySelectorAll('body, body *')) {
    if (SKIP.has(el.tagName)) continue;
    const cs = getComputedStyle(el);
    if (!shown(el, cs)) continue;
    const r = el.getBoundingClientRect();
    if (r.width <= 0 || r.height <= 0) continue;
    // Backgrounds count by the area they paint; text by the area its glyphs roughly cover; borders by their length.
    add(rgbOf(cs.backgroundColor), Math.min(r.width, vw) * r.height);
    const bw = parseFloat(cs.borderTopWidth) || 0;
    if (bw > 0 && cs.borderTopStyle !== 'none') add(rgbOf(cs.borderTopColor), (r.width + r.height) * bw);
    let chars = 0;
    for (const n of el.childNodes) if (n.nodeType === 3) chars += n.textContent.trim().length;
    if (chars > 0) {
      const size = parseFloat(cs.fontSize);
      const family = cs.fontFamily.split(',')[0].replace(/["']/g, '').trim();
      add(rgbOf(cs.color), chars * (0.5 * size) * (1.2 * size));
      families[family] = (families[family] || 0) + chars;
      if (chars >= 3 && size > largest.size) largest = { size, family };
      if (size <= 24) bodyChars[family] = (bodyChars[family] || 0) + chars;
    }
  }
  // The page's own background, which the loop above cannot see when it is set on <html> or <body> alone.
  const canvas = rgbOf(getComputedStyle(document.body).backgroundColor) || rgbOf(getComputedStyle(document.documentElement).backgroundColor) || [255, 255, 255];
  add(canvas, vw * docH);

  // ---- sections ----
  const block = (el) => { const cs = getComputedStyle(el); const r = el.getBoundingClientRect();
    return !SKIP.has(el.tagName) && cs.display !== 'none' && cs.visibility !== 'hidden' && cs.position !== 'fixed' && r.width > 0 && r.height >= 40; };
  const kids = (el) => Array.from(el.children).filter(block);
  let root = document.querySelector('main') || document.body;
  for (let i = 0; i < 3; i++) {
    const k = kids(root);
    if (k.length === 1 && k[0].getBoundingClientRect().height >= 0.8 * root.getBoundingClientRect().height && k[0].tagName === 'DIV') root = k[0]; else break;  // only a plain div is a wrapper
  }
  let secs = kids(root).filter((e) => !/^(NAV)$/.test(e.tagName) && !(e.tagName === 'HEADER' && !(e.querySelector('h1') && e.getBoundingClientRect().height >= 0.4 * vh)));
  const header = document.body.querySelector(':scope > header');
  if (header && header.querySelector('h1') && block(header) && header.getBoundingClientRect().height >= 0.4 * vh && !secs.includes(header)) secs.unshift(header);
  const footer = document.body.querySelector(':scope > footer') || root.querySelector(':scope > footer');
  if (footer && block(footer) && !secs.includes(footer)) secs.push(footer);
  secs = secs.slice(0, 14);

  const lum = (rgb) => (0.2126 * rgb[0] + 0.7152 * rgb[1] + 0.0722 * rgb[2]) / 255;
  const groundLum = lum(canvas);
  const sections = secs.map((sec) => {
    const rect = sec.getBoundingClientRect();
    const all = Array.from(sec.querySelectorAll('*')).slice(0, 600);
    const inText = (e) => e.parentElement && e.parentElement.closest('h1,h2,h3,h4,h5,h6,p,button,label');
    // Content items: block-level boxes with their own text or media. Words and letters wrapped in spans by split-text
    // effects belong to their heading or paragraph, so they are not items.
    const items = all.filter((e) => {
      if (SKIP.has(e.tagName)) return false;
      const cs = getComputedStyle(e); const r = e.getBoundingClientRect();
      if (cs.display === 'none' || cs.visibility === 'hidden' || cs.display === 'inline' || r.width < 24 || r.height < 12) return false;
      if (r.width >= rect.width * 0.85 || inText(e)) return false;
      const own = Array.from(e.childNodes).some((n) => n.nodeType === 3 && n.textContent.trim().length > 1);
      return own || /^(IMG|SVG|CANVAS|VIDEO|PICTURE)$/i.test(e.tagName);
    });
    const boxes = items.map((e) => e.getBoundingClientRect());
    const leaf = boxes.filter((b, i) => !items.some((o, j) => j !== i && items[i].contains(o)));
    // Columns: the most items that sit side by side, counted only where together they span at least half the section.
    // That is what separates a real split from two small labels in the corners of a hero.
    let cols = 1;
    for (const b of leaf) {
      const y = (b.top + b.bottom) / 2;
      const row = leaf.filter((o) => o.top <= y && o.bottom >= y);
      const span = row.reduce((t, o) => t + o.width, 0);
      if (row.length > cols && span >= 0.5 * rect.width) cols = row.length;
    }
    // The repeated group that covers the most of the section (not the largest count, which latches onto decoration such
    // as the twelve ticks of a timeline drawn inside an illustration). Siblings of one tag, so variants with different
    // class names still count. perRow is the most of them that share a row, by vertical overlap.
    let repeat = 0, perRow = 0, rowPx = 0, bestArea = 0;
    for (const parent of [sec, ...all]) {
      if (parent.closest('h1,h2,h3,h4,h5,h6,p,button,label')) continue;
      const groups = {};
      for (const c of parent.children) {
        if (SKIP.has(c.tagName)) continue;
        const cs = getComputedStyle(c); const r = c.getBoundingClientRect();
        if (cs.display === 'none' || cs.display === 'inline' || r.width * r.height < 0.008 * vw * vh) continue;
        // Repeated structure has structure of its own (a card, a list row, a figure). Bare paragraphs and links do not.
        if (c.querySelectorAll('*').length < 2 && !/^(IMG|SVG|CANVAS|VIDEO|PICTURE)$/i.test(c.tagName)) continue;
        (groups[c.tagName] = groups[c.tagName] || []).push(r);
      }
      for (const g of Object.values(groups)) {
        if (g.length < 3) continue;
        const area = g.reduce((t, r) => t + r.width * r.height, 0);
        if (area >= 0.08 * rect.width * rect.height && area > bestArea) {
          bestArea = area; repeat = g.length; rowPx = Math.round(g.reduce((t, r) => t + r.height, 0) / g.length);
          const overlap = (r, o) => Math.min(r.bottom, o.bottom) - Math.max(r.top, o.top) >= 0.4 * Math.min(r.height, o.height);
          perRow = Math.max(...g.map((r) => g.filter((o) => overlap(r, o)).length));
        }
      }
    }
    // A sticky element narrower than the section is a sidebar that stays while the rest scrolls.
    let stickySide = false;
    for (const e of [sec, ...all.slice(0, 200)]) {
      if (getComputedStyle(e).position === 'sticky' && e.getBoundingClientRect().width < 0.7 * rect.width) { stickySide = true; break; }
    }
    const bg = rgbOf(getComputedStyle(sec).backgroundColor);
    const band = !!bg && rect.width >= 0.95 * vw && Math.abs(lum(bg) - groundLum) > 0.2;
    let maxFont = 0, chars = 0;
    for (const e of [sec, ...all]) {
      let c = 0;
      for (const n of e.childNodes) if (n.nodeType === 3) c += n.textContent.trim().length;
      if (c > 0) { chars += c; maxFont = Math.max(maxFont, parseFloat(getComputedStyle(e).fontSize)); }
    }
    return { tag: sec.tagName.toLowerCase(), top: Math.round(rect.top + window.scrollY), px: Math.round(rect.height), height: +(rect.height / vh).toFixed(2),
             cols: Math.min(cols, 6), repeat, perRow, rowPx, stickySide, band, maxFont, chars, vw, vh, hasH1: !!sec.querySelector('h1') };
  });

  const by = (o) => Object.entries(o).sort((a, b) => b[1] - a[1]);
  const body = by(bodyChars);
  return { title: document.title, viewport: [vw, vh], docHeight: docH, display: largest.family, displaySize: largest.size,
           text: body.length ? body[0][0] : null, families: by(families).slice(0, 8), colors: by(colors).slice(0, 40),
           canvas: hex(canvas), sections };
}
"""


# Draws each section's outline and token on the page, so a screenshot shows what the classifier saw.
ANNOTATE_JS = r"""
(items) => {
  const layer = document.createElement('div');
  layer.style.cssText = 'position:absolute;left:0;top:0;width:100%;height:0;pointer-events:none;z-index:2147483647';
  for (const it of items) {
    const box = document.createElement('div');
    box.style.cssText = `position:absolute;left:0;right:0;top:${it.top}px;height:${it.px}px;outline:3px solid rgba(220,20,60,.85);outline-offset:-3px`;
    const tag = document.createElement('div');
    tag.textContent = it.label;
    tag.style.cssText = 'position:absolute;left:8px;top:8px;background:#dc143c;color:#fff;font:600 14px/1 monospace;padding:5px 8px;border-radius:3px';
    box.appendChild(tag);
    layer.appendChild(box);
  }
  document.body.appendChild(layer);
}
"""


# --------------------------------------------------------------------------
# Colour.
# --------------------------------------------------------------------------
def hex_to_rgb(value: str) -> tuple[int, int, int]:
    return int(value[1:3], 16), int(value[3:5], 16), int(value[5:7], 16)


def srgb_to_oklch(r: int, g: int, b: int) -> tuple[float, float, float]:
    lin = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in (v / 255 for v in (r, g, b))]
    l = 0.4122214708 * lin[0] + 0.5363325363 * lin[1] + 0.0514459929 * lin[2]
    m = 0.2119034982 * lin[0] + 0.6806995451 * lin[1] + 0.1073969566 * lin[2]
    s = 0.0883024619 * lin[0] + 0.2817188376 * lin[1] + 0.6299787005 * lin[2]
    l_, m_, s_ = (math.copysign(abs(v) ** (1 / 3), v) for v in (l, m, s))
    big_l = 0.2104542553 * l_ + 0.7936177850 * m_ - 0.0040720468 * s_
    a = 1.9779984951 * l_ - 2.4285922050 * m_ + 0.4505937099 * s_
    bb = 0.0259040371 * l_ + 0.7827717662 * m_ - 0.8086757660 * s_
    return big_l, math.hypot(a, bb), math.degrees(math.atan2(bb, a)) % 360


def describe_color(value: str) -> dict:
    L, C, h = srgb_to_oklch(*hex_to_rgb(value))
    return {"hex": value, "lightness": round(L, 3), "chroma": round(C, 3), "hue": round(h, 1)}


def pick_ground(canvas: str, colors: list) -> dict:
    """The dominant background by painted area, which is the colour the page reads against."""
    weights = {k: w for k, w in colors}
    weights.setdefault(canvas, 0)
    ground = describe_color(max(weights, key=weights.get))
    ground["mode"] = "light" if ground["lightness"] >= 0.6 else "dark"
    return ground


def pick_accent(colors: list, ground_hex: str) -> dict | None:
    """The most prominent saturated colour, by painted area. None when the page is achromatic."""
    best, best_w = None, 0.0
    for value, weight in colors:
        if value == ground_hex:
            continue
        d = describe_color(value)
        if d["chroma"] >= ACCENT_MIN_CHROMA and weight > best_w:
            best, best_w = d, weight
    if best is None:
        return None
    band = default_band(best["hue"])
    return {**best, "default_band": band}


# --------------------------------------------------------------------------
# Type.
# --------------------------------------------------------------------------
def load_popular() -> dict:
    data = json.loads(POPULAR.read_text(encoding="utf-8"))
    return {"ranks": {f["family"].lower(): f["rank"] for f in data["families"]}, "cutoff": data["common_rank_cutoff"],
            "listed": len(data["families"])}


def font_tier(family: str | None, popular: dict) -> str:
    """'system' for a built-in family, 'common' inside the most popular hundred, 'popular' inside the listed tier, else 'other'."""
    if not family:
        return "none"
    key = family.lower()
    if key in SYSTEM_FAMILIES:
        return "system"
    rank = popular["ranks"].get(key)
    if rank is None:
        return "other"
    return "common" if rank <= popular["cutoff"] else "popular"


# --------------------------------------------------------------------------
# Structure.
# --------------------------------------------------------------------------
def classify_section(s: dict, index: int, last: int) -> str:
    """One token per section, from how it is laid out: a role, a colon, and a layout."""
    if s["tag"] == "footer" or (index == last and s["tag"] == "footer"):
        role = "footer"
    elif index == 0 and (s["hasH1"] or s["tag"] == "header"):
        role = "hero"
    else:
        role = "section"
    cols, repeat = s["cols"], s["repeat"]
    big_type = s["maxFont"] >= 0.05 * s["vw"]
    if s["stickySide"]:
        layout = "split-sticky"
    elif repeat >= 3 and s["perRow"] == 1:
        # One member per row. Short rows are an index or list; tall rows are feature rows, and with two columns inside
        # each one they are the alternating image-and-text rows.
        layout = "index" if s["rowPx"] < COMPACT_ROW * s.get("vh", 900) else ("rows-split" if cols >= 2 else "rows")
    elif repeat >= 3 and s["perRow"] >= 2:
        layout = f"grid{min(s['perRow'], 4)}"
    elif cols == 2:
        layout = "split"
    elif cols >= 3:
        layout = "multi"
    elif s["band"] and s["chars"] < 220:
        layout = "band"
    elif big_type and s["chars"] < 220:
        layout = "statement"
    else:
        layout = "stack"
    return f"{role}:{layout}"


def token_cost(a: str, b: str) -> float:
    if a == b:
        return 0.0
    return 0.5 if a.split(":")[1] == b.split(":")[1] else 1.0  # same layout in a different role is half a difference


def sequence_distance(a: list[str], b: list[str]) -> float:
    """Edit distance between two section sequences, from 0 (identical) to 1 (nothing in common), over the longer length."""
    if not a and not b:
        return 0.0
    prev = [float(j) for j in range(len(b) + 1)]
    for i, x in enumerate(a, 1):
        cur = [float(i)]
        for j, y in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + token_cost(x, y)))
        prev = cur
    return round(prev[-1] / max(len(a), len(b)), 3)


# --------------------------------------------------------------------------
# Fingerprint and metrics (pure).
# --------------------------------------------------------------------------
def fingerprint(raw: dict, popular: dict) -> dict:
    ground = pick_ground(raw["canvas"], raw["colors"])
    accent = pick_accent(raw["colors"], ground["hex"])
    sections = raw["sections"]
    tokens = [classify_section(s, i, len(sections) - 1) for i, s in enumerate(sections)]
    return {
        "title": raw["title"], "viewport": raw["viewport"],
        "display": raw["display"], "display_tier": font_tier(raw["display"], popular),
        "text": raw["text"], "text_tier": font_tier(raw["text"], popular),
        "families": raw["families"][:5],
        "ground": ground, "accent": accent,
        "sequence": tokens, "section_count": len(sections),
    }


def circular(hues: list[float]) -> tuple[float | None, float | None]:
    """Mean direction and concentration R (0 = spread evenly round the wheel, 1 = all the same hue)."""
    if not hues:
        return None, None
    x = sum(math.cos(math.radians(h)) for h in hues) / len(hues)
    y = sum(math.sin(math.radians(h)) for h in hues) / len(hues)
    return round(math.degrees(math.atan2(y, x)) % 360, 1), round(math.hypot(x, y), 3)


def modal(values: list) -> tuple[object, float]:
    counts = Counter(v for v in values if v is not None)
    if not counts:
        return None, 0.0
    value, n = counts.most_common(1)[0]
    return value, round(n / sum(counts.values()), 3)


def mean_pairwise(seqs: list[list[str]]) -> float | None:
    pairs = list(itertools.combinations(seqs, 2))
    if not pairs:
        return None
    return round(sum(sequence_distance(a, b) for a, b in pairs) / len(pairs), 3)


def modal_opening(fps: list[dict], k: int = 3) -> tuple[list[str] | None, float | None]:
    """The most common first k section tokens among builds that have that many sections, and the share of them that open that way."""
    openings = [tuple(f["sequence"][:k]) for f in fps if len(f["sequence"]) >= k]
    if not openings:
        return None, None
    mode, share = modal(openings)
    return list(mode), share


def summarize_cell(fps: list[dict]) -> dict:
    n = len(fps)
    hues = [f["accent"]["hue"] for f in fps if f["accent"]]
    mean_hue, concentration = circular(hues)
    display_mode, display_share = modal([f["display"] for f in fps])
    text_mode, text_share = modal([f["text"] for f in fps])
    opening, opening_share = modal_opening(fps)
    return {
        "n": n, "anecdotal": n < MIN_CELL,
        "display_modal": display_mode, "display_modal_share": display_share, "display_distinct": len({f["display"] for f in fps if f["display"]}),
        "text_modal": text_mode, "text_modal_share": text_share,
        "common_tier_share": round(sum("common" in (f["display_tier"], f["text_tier"]) for f in fps) / n, 3) if n else None,
        "popular_tier_share": round(sum(bool({f["display_tier"], f["text_tier"]} & {"common", "popular"}) for f in fps) / n, 3) if n else None,
        "accent_mean_hue": mean_hue, "accent_concentration": concentration,
        "accent_in_default_band_share": round(sum(bool(f["accent"] and f["accent"]["default_band"]) for f in fps) / n, 3) if n else None,
        "achromatic": sum(f["accent"] is None for f in fps),
        "light_share": round(sum(f["ground"]["mode"] == "light" for f in fps) / n, 3) if n else None,
        "sequence_distance": mean_pairwise([f["sequence"] for f in fps]),
        "opening_modal": opening, "opening_modal_share": opening_share,
    }


def cross_condition(base: list[dict], other: list[dict]) -> dict:
    """How far a second condition's builds are from the first condition's habits."""
    b_display, _ = modal([f["display"] for f in base])
    b_text, _ = modal([f["text"] for f in base])
    b_ground, _ = modal([f["ground"]["mode"] for f in base])
    base_band = sum(bool(f["accent"] and f["accent"]["default_band"]) for f in base) / len(base)
    pairs = [(a["sequence"], b["sequence"]) for a in base for b in other]
    return {
        "reference_display": b_display, "reference_text": b_text, "reference_ground": b_ground,
        "display_matches_reference": round(sum(f["display"] == b_display for f in other) / len(other), 3),
        "text_matches_reference": round(sum(f["text"] == b_text for f in other) / len(other), 3),
        "ground_matches_reference": round(sum(f["ground"]["mode"] == b_ground for f in other) / len(other), 3),
        "reference_default_band_share": round(base_band, 3),
        "default_band_share": round(sum(bool(f["accent"] and f["accent"]["default_band"]) for f in other) / len(other), 3),
        "cross_sequence_distance": round(sum(sequence_distance(a, b) for a, b in pairs) / len(pairs), 3) if pairs else None,
    }


def reuse_across_briefs(by_brief: dict[str, list[dict]]) -> dict:
    """For one condition: how many different briefs each display font was used on."""
    used: dict[str, set] = defaultdict(set)
    for brief, fps in by_brief.items():
        for f in fps:
            if f["display"]:
                used[f["display"]].add(brief)
    briefs = len(by_brief)
    ranked = sorted(used.items(), key=lambda kv: (-len(kv[1]), kv[0]))
    return {"briefs": briefs, "distinct_display_fonts": len(used),
            "most_reused": [{"family": fam, "briefs": len(b)} for fam, b in ranked[:3] if len(b) >= 2]}


def analyse(fps_by_cell: dict[tuple[str, str], list[dict]], baseline_name: str = "baseline") -> dict:
    """fps_by_cell maps (brief, condition) to fingerprints. Returns every metric the report shows."""
    cells = {f"{brief}|{cond}": summarize_cell(fps) | {"brief": brief, "condition": cond} for (brief, cond), fps in fps_by_cell.items()}
    briefs = sorted({b for b, _ in fps_by_cell})
    conditions = sorted({c for _, c in fps_by_cell})
    compare = {}
    for brief in briefs:
        base = fps_by_cell.get((brief, baseline_name))
        if not base:
            continue
        for cond in conditions:
            if cond != baseline_name and fps_by_cell.get((brief, cond)):
                compare[f"{brief}|{cond}"] = cross_condition(base, fps_by_cell[(brief, cond)]) | {"brief": brief, "condition": cond}
    reuse = {cond: reuse_across_briefs({b: fps_by_cell[(b, cond)] for b in briefs if (b, cond) in fps_by_cell}) for cond in conditions}
    pooled = {cond: summarize_cell([f for (b, c), fps in fps_by_cell.items() if c == cond for f in fps]) for cond in conditions}
    return {"cells": cells, "compare": compare, "reuse": reuse, "pooled": pooled, "briefs": briefs, "conditions": conditions,
            "baseline": baseline_name, "min_cell": MIN_CELL}


# --------------------------------------------------------------------------
# Report.
# --------------------------------------------------------------------------
def pct(v) -> str:
    return "n/a" if v is None else f"{round(v * 100)}%"


def num(v) -> str:
    return "n/a" if v is None else f"{v:g}"


def render_report(result: dict, fps_by_cell: dict) -> str:
    out = ["# Convergence report", "",
           "How much the built sites resemble each other, measured from the rendered pages. This is not a quality score and "
           "not a Creativity score: builds can differ and all be poor, or resemble each other and all be right. Read the "
           "counts, not only the ratios. A cell with fewer than "
           f"{result['min_cell']} builds is marked *anecdotal*.", ""]
    out += ["## Within each brief and condition", "",
            "| Brief | Condition | Builds | Display fonts used | Most common display font (share) | Common-tier font (share) | Accent in default band | Accent hue concentration | Light ground | Section-order distance | Most common opening (share) |",
            "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |"]
    for key in sorted(result["cells"]):
        c = result["cells"][key]
        flag = " (anecdotal)" if c["anecdotal"] else ""
        out.append(f"| {c['brief']} | {c['condition']} | {c['n']}{flag} | {c['display_distinct']} | {c['display_modal'] or 'n/a'} ({pct(c['display_modal_share'])}) "
                   f"| {pct(c['common_tier_share'])} | {pct(c['accent_in_default_band_share'])} | {num(c['accent_concentration'])} "
                   f"| {pct(c['light_share'])} | {num(c['sequence_distance'])} | {' > '.join(c['opening_modal']) if c['opening_modal'] else 'n/a'} ({pct(c['opening_modal_share'])}) |")
    out += ["", "- *Common-tier font*: the display or text font is among the 100 most popular Google Fonts families.",
            "- *Accent in default band*: the accent hue is in the peach and orange band (15 to 80 degrees) or the indigo and violet band (262 to 308) that generated sites default to.",
            "- *Hue concentration*: 1 means every accent has the same hue, 0 means they are spread evenly round the wheel. It is only meaningful with several builds.",
            "- *Section-order distance*: 0 means identical page structure, 1 means nothing in common; it needs two or more builds.", ""]
    if result["compare"]:
        out += [f"## Against the {result['baseline']} condition", "",
                f"Does the other condition still land on what {result['baseline']} builds converge on? A low match with the reference means the builds left that default.", "",
                "| Brief | Condition | Reference display font | Display font matches it | Text font matches | Ground matches | Accent in default band (reference, this) | Section-order distance to reference |",
                "| --- | --- | --- | --- | --- | --- | --- | --- |"]
        for key in sorted(result["compare"]):
            c = result["compare"][key]
            out.append(f"| {c['brief']} | {c['condition']} | {c['reference_display'] or 'n/a'} | {pct(c['display_matches_reference'])} | {pct(c['text_matches_reference'])} "
                       f"| {pct(c['ground_matches_reference'])} | {pct(c['reference_default_band_share'])}, {pct(c['default_band_share'])} | {num(c['cross_sequence_distance'])} |")
        out.append("")
    out += ["## The same font on different briefs", "",
            "Using one display font on unrelated briefs is the clearest sign of mode collapse. Briefs differ in audience and tone, so a design that "
            "fits one should rarely fit the others.", "",
            "| Condition | Briefs | Distinct display fonts | Most reused |", "| --- | --- | --- | --- |"]
    for cond in result["conditions"]:
        r = result["reuse"][cond]
        reused = ", ".join(f"{m['family']} on {m['briefs']} briefs" for m in r["most_reused"]) or "none reused"
        out.append(f"| {cond} | {r['briefs']} | {r['distinct_display_fonts']} | {reused} |")
    out += ["", "## Each build", "",
            "| Brief | Condition | Run | Display / text font | Ground | Accent | Section order |", "| --- | --- | --- | --- | --- | --- | --- |"]
    for (brief, cond), fps in sorted(fps_by_cell.items()):
        for i, f in enumerate(fps, 1):
            a = f["accent"]
            accent = f"{a['hex']} (hue {a['hue']:g}{', ' + a['default_band'] if a['default_band'] else ''})" if a else "none (achromatic)"
            out.append(f"| {brief} | {cond} | {i} | {f['display']} ({f['display_tier']}) / {f['text']} ({f['text_tier']}) | {f['ground']['mode']} {f['ground']['hex']} "
                       f"| {accent} | {' > '.join(f['sequence'])} |")
    out += ["", "## Limits of this measurement", "",
            "- One page load at one viewport, with the first screenful of scripts run. Content that appears only after interaction is not seen.",
            "- Fonts are read from the CSS the page declares, not from what the browser finally drew. A fallback font is reported as its declared name.",
            "- The accent is the most prominent saturated colour by painted area, which is usually, but not always, the one the designer meant.",
            "- Section layouts are classified by rules from measured geometry (columns, repeated blocks, stickiness, bands). They separate a card grid "
            "from a list from a split, not finer differences. Two sites can share a token sequence and still look unlike each other.",
            "- It measures similarity between builds. It says nothing about whether any build is good, and it cannot tell a deliberate shared choice from a default.", ""]
    return "\n".join(out)


# --------------------------------------------------------------------------
# Driver.
# --------------------------------------------------------------------------
class ManifestError(Exception):
    pass


def load_manifest(path: Path) -> list[dict]:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ManifestError(f"cannot read manifest {path}: {exc}")
    runs = data.get("runs")
    if not isinstance(runs, list) or not runs:
        raise ManifestError("manifest needs a non-empty 'runs' list")
    base, default_brief, seen, out = path.resolve().parent, None, set(), []
    if data.get("brief"):
        default_brief = Path(str(data["brief"])).stem
    for run in runs:
        brief = run.get("brief") or default_brief
        for key, value in (("brief", brief), ("condition", run.get("condition")), ("run", run.get("run")), ("site", run.get("site"))):
            if value in (None, ""):
                raise ManifestError(f"every run needs '{key}': {run}")
        ident = (brief, run["condition"], run["run"])
        if ident in seen:
            raise ManifestError(f"duplicate run: {ident}")
        seen.add(ident)
        site = (base / run["site"]).resolve()
        if not (site / run.get("page", "index.html")).is_file():
            raise ManifestError(f"{site} has no {run.get('page', 'index.html')}")
        out.append({"brief": brief, "condition": run["condition"], "run": run["run"], "site": site, "page": run.get("page", "index.html")})
    return out


def measure(runs: list[dict], viewport: tuple[int, int], screens: Path | None = None) -> list[dict]:
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        sys.exit("Playwright is required: pip install playwright && python3 -m playwright install chromium")
    from check_site import scroll_through, serve
    results = []
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        for run in runs:
            server, base = serve(run["site"])
            try:
                page = browser.new_page(viewport={"width": viewport[0], "height": viewport[1]})
                page.goto(f"{base}/{run['page']}", wait_until="load", timeout=45000)
                try:
                    page.wait_for_load_state("networkidle", timeout=8000)
                except Exception:
                    pass  # long-polling pages never go idle
                page.wait_for_timeout(1500)  # intro animations and font swaps settle
                scroll_through(page)  # content that reveals on scroll must be present, or it is missing from the measurement
                raw = page.evaluate(FINGERPRINT_JS)
                if screens:
                    sections = raw["sections"]
                    labels = [{"top": s["top"], "px": s["px"], "label": f"{i + 1}  {classify_section(s, i, len(sections) - 1)}"}
                              for i, s in enumerate(sections)]
                    page.evaluate(ANNOTATE_JS, labels)
                    page.screenshot(path=str(screens / f"{run['brief']}__{run['condition']}-{run['run']}.png"), full_page=True)
                page.close()
            finally:
                server.shutdown()
                server.server_close()
            results.append({**{k: run[k] for k in ("brief", "condition", "run")}, "raw": raw})
        browser.close()
    return results


def group(fingerprints: list[dict]) -> dict[tuple[str, str], list[dict]]:
    cells: dict[tuple[str, str], list[dict]] = defaultdict(list)
    for item in sorted(fingerprints, key=lambda x: (x["brief"], x["condition"], x["run"])):
        cells[(item["brief"], item["condition"])].append(item["fingerprint"])
    return dict(cells)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("manifest", nargs="?", type=Path, help="manifest of runs (omit with --from-fingerprints)")
    ap.add_argument("--out", type=Path, default=Path("evals/out/convergence"), help="output folder (default evals/out/convergence)")
    ap.add_argument("--from-fingerprints", type=Path, help="reuse saved fingerprints instead of rendering the sites")
    ap.add_argument("--viewport", default="1440x900", help="WIDTHxHEIGHT (default 1440x900)")
    ap.add_argument("--baseline", default="baseline", help="name of the reference condition (default baseline)")
    ap.add_argument("--no-screenshots", action="store_true", help="skip the annotated full-page screenshots")
    args = ap.parse_args(argv)
    popular = load_popular()
    args.out.mkdir(parents=True, exist_ok=True)
    fp_dir = args.out / "fingerprints"

    if args.from_fingerprints:
        items = [json.loads(p.read_text(encoding="utf-8")) for p in sorted(args.from_fingerprints.glob("*.json"))]
        if not items:
            sys.exit(f"no fingerprints in {args.from_fingerprints}")
    else:
        if not args.manifest:
            ap.error("give a manifest, or --from-fingerprints")
        try:
            runs = load_manifest(args.manifest)
        except ManifestError as exc:
            sys.exit(f"error: {exc}")
        try:
            w, h = (int(v) for v in args.viewport.lower().split("x"))
        except ValueError:
            ap.error("--viewport must look like 1440x900")
        fp_dir.mkdir(parents=True, exist_ok=True)
        screens = None if args.no_screenshots else args.out / "screens"
        if screens:
            screens.mkdir(parents=True, exist_ok=True)
        items = []
        for m in measure(runs, (w, h), screens):
            item = {k: m[k] for k in ("brief", "condition", "run")} | {"fingerprint": fingerprint(m["raw"], popular), "raw": m["raw"]}
            (fp_dir / f"{m['brief']}__{m['condition']}-{m['run']}.json").write_text(json.dumps(item, indent=2), encoding="utf-8")
            items.append(item)
    # Fingerprints are recomputed from raw data so a change to the rules applies to saved measurements too.
    for item in items:
        item["fingerprint"] = fingerprint(item["raw"], popular)
    by_cell = group(items)
    result = analyse({k: v for k, v in by_cell.items()}, args.baseline)
    (args.out / "convergence.json").write_text(json.dumps(result, indent=2, default=list), encoding="utf-8")
    report = render_report(result, by_cell)
    (args.out / "convergence.md").write_text(report, encoding="utf-8")
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    print(report)
    return 0


if __name__ == "__main__":
    sys.exit(main())
