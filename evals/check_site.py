#!/usr/bin/env python3
"""Measure a generated website against objective usability checks.

Gives a scorer evidence that screenshots cannot: sideways overflow and words
broken mid-word at three widths, semantics, computed text contrast, keyboard focus visibility, content
without JavaScript, behavior under reduced motion, link validity, and weight.

It is not an accessibility audit. Passing it does not mean a site is accessible,
and several checks are heuristics (marked in each detail). Use it as evidence
for evals/rubric.md alongside the screenshots it saves, never in place of them.

Usage:
    python3 evals/check_site.py path/to/site --out evals/out/my-run
    python3 evals/check_site.py https://example.com --out evals/out/ref

Requires: pip install playwright && python3 -m playwright install chromium
Exit status is 1 when a critical blocker is found.
"""
from __future__ import annotations

import argparse
import functools
import http.server
import json
import sys
import threading
from pathlib import Path
from urllib.parse import urljoin, urlparse

WIDTHS = (320, 768, 1440)
PHONE = {"width": 390, "height": 844}
HEAVY_PAGE_BYTES = 2_500_000

# --------------------------------------------------------------------------
# In-page scripts. Each returns plain JSON-able data.
# --------------------------------------------------------------------------
SEMANTICS_JS = r"""
() => {
  const shown = (el) => {
    const cs = getComputedStyle(el);
    if (cs.display === 'none' || cs.visibility === 'hidden') return false;
    const r = el.getBoundingClientRect();
    return r.width > 0 && r.height > 0;
  };
  const text = (id) => (document.getElementById(id) || {}).textContent || '';
  const nameOf = (el) => {
    const label = (el.getAttribute('aria-label') || '').trim();
    if (label) return label;
    const by = el.getAttribute('aria-labelledby');
    if (by) { const t = by.split(/\s+/).map(text).join(' ').trim(); if (t) return t; }
    if (el.tagName === 'INPUT' && ['submit', 'button', 'reset'].includes(el.type)) return (el.value || '').trim();
    if (el.labels && el.labels.length) { const t = Array.from(el.labels).map((l) => l.textContent).join(' ').trim(); if (t) return t; }
    const own = (el.textContent || '').trim();
    if (own) return own;
    const img = el.querySelector('img[alt]');
    if (img && img.alt.trim()) return img.alt.trim();
    const svg = el.querySelector('svg title');
    if (svg && svg.textContent.trim()) return svg.textContent.trim();
    return (el.getAttribute('title') || '').trim();
  };
  const describe = (el) => el.tagName.toLowerCase() + (el.className && typeof el.className === 'string' ? '.' + el.className.trim().split(/\s+/)[0] : '');

  const levels = Array.from(document.querySelectorAll('h1,h2,h3,h4,h5,h6')).filter(shown).map((h) => +h.tagName[1]);
  const skips = [];
  levels.forEach((l, i) => { if (i > 0 && l > levels[i - 1] + 1) skips.push(`h${levels[i - 1]} to h${l}`); });

  const noAlt = Array.from(document.querySelectorAll('img')).filter((i) => !i.hasAttribute('alt') && i.getAttribute('role') !== 'presentation' && i.getAttribute('aria-hidden') !== 'true').map(describe);
  const links = Array.from(document.querySelectorAll('a')).filter(shown);
  const placeholderLinks = links.filter((a) => { const h = a.getAttribute('href'); return !h || h === '#' || /^javascript:/i.test(h); }).map(describe);
  const unnamed = Array.from(document.querySelectorAll('a[href], button, [role=button], [role=link]')).filter(shown).filter((e) => !nameOf(e)).map(describe);
  const unlabeled = Array.from(document.querySelectorAll('input:not([type=hidden]):not([type=submit]):not([type=button]), select, textarea')).filter(shown).filter((e) => !nameOf(e)).map(describe);
  const noDims = Array.from(document.images).filter((i) => !i.getAttribute('width') && !i.getAttribute('height') && !i.style.width && !i.style.height).length;

  return {
    lang: document.documentElement.getAttribute('lang') || '',
    title: (document.title || '').trim(),
    viewportMeta: !!document.querySelector('meta[name=viewport]'),
    h1Count: levels.filter((l) => l === 1).length,
    headingSkips: skips,
    main: !!document.querySelector('main, [role=main]'),
    imagesWithoutAlt: noAlt,
    placeholderLinks, unnamedControls: unnamed, unlabeledFields: unlabeled,
    positiveTabindex: document.querySelectorAll('[tabindex]:not([tabindex="0"]):not([tabindex^="-"])').length,
    imagesWithoutDimensions: noDims, imageCount: document.images.length,
    textLength: (document.body.innerText || '').length,
    hrefs: Array.from(document.querySelectorAll('a[href]')).map((a) => a.getAttribute('href')),
    ids: Array.from(document.querySelectorAll('[id], a[name]')).map((e) => e.id || e.getAttribute('name')),
    fonts: Array.from(document.fonts).filter((f) => f.status === 'loaded').length,
    scrollBehavior: getComputedStyle(document.documentElement).scrollBehavior,
  };
}
"""

CONTRAST_JS = r"""
() => {
  const canvas = document.createElement('canvas'); canvas.width = canvas.height = 1;
  const ctx = canvas.getContext('2d', { willReadFrequently: true });
  const cache = new Map();
  const rgba = (css) => {
    if (cache.has(css)) return cache.get(css);
    ctx.clearRect(0, 0, 1, 1); ctx.fillStyle = '#000'; ctx.fillStyle = css; ctx.fillRect(0, 0, 1, 1);
    const d = ctx.getImageData(0, 0, 1, 1).data; const v = [d[0], d[1], d[2], d[3] / 255];
    cache.set(css, v); return v;
  };
  const over = (t, b) => [0, 1, 2].map((i) => t[i] * t[3] + b[i] * (1 - t[3]));
  const lum = (c) => { const f = (v) => { v /= 255; return v <= 0.03928 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4); }; return 0.2126 * f(c[0]) + 0.7152 * f(c[1]) + 0.0722 * f(c[2]); };
  const opacityChain = (el) => { let o = 1; for (let n = el; n; n = n.parentElement) o *= parseFloat(getComputedStyle(n).opacity); return o; };
  // A ::before or ::after that paints a fill (common for buttons) is invisible to the DOM tree.
  // Pseudo-elements 4px or thinner are decoration (underline bars, rules), not a backdrop for text.
  const pseudoPaints = (n) => ['::before', '::after'].some((p) => {
    const ps = getComputedStyle(n, p);
    if (ps.content === 'none' || ps.content === 'normal') return false;
    const w = parseFloat(ps.width), h = parseFloat(ps.height);
    if ((!isNaN(h) && h <= 4) || (!isNaN(w) && w <= 4)) return false;
    return ps.backgroundImage !== 'none' || rgba(ps.backgroundColor)[3] > 0.05;
  });
  const background = (el) => {
    const layers = []; let opaque = false;
    for (let n = el; n; n = n.parentElement) {
      const cs = getComputedStyle(n);
      if (cs.backgroundImage !== 'none' || pseudoPaints(n)) return null;  // gradient, image, or pseudo-element fill behind text: cannot be measured
      const c = rgba(cs.backgroundColor);
      if (c[3] > 0) { layers.push(c); if (c[3] >= 0.999) { opaque = true; break; } }
    }
    let base = [255, 255, 255];
    for (let i = layers.length - 1; i >= 0; i--) base = over(layers[i], base);
    return { rgb: base, opaque };
  };

  // Anything that paints a backdrop but is not an ancestor of the text makes the real
  // background unknowable from the DOM tree alone (z-order is not available), so such text is
  // reported as unmeasurable instead of being guessed at.
  const sx = window.scrollX, sy = window.scrollY, vw = window.innerWidth, vh = window.innerHeight;
  const candidates = [];
  for (const c of document.querySelectorAll('body *, body')) {
    const cs = getComputedStyle(c);
    if (cs.display === 'none' || cs.visibility === 'hidden') continue;
    const media = ['VIDEO', 'CANVAS', 'IMG', 'PICTURE', 'IFRAME'].includes(c.tagName);
    const paints = media || cs.backgroundImage !== 'none' || rgba(cs.backgroundColor)[3] > 0.05 || pseudoPaints(c);
    if (!paints) continue;
    const r = c.getBoundingClientRect();
    if (r.width === 0 || r.height === 0) continue;
    const backdrop = cs.position === 'fixed' && r.width * r.height >= 0.8 * vw * vh;  // covers the viewport at any scroll position
    candidates.push({ el: c, backdrop, l: r.left + sx, t: r.top + sy, r: r.right + sx, b: r.bottom + sy });
  }
  // `opaque` means an ancestor already paints a solid background, so a viewport-sized backdrop behind it is irrelevant.
  const behind = (el, rect, opaque) => candidates.some((c) =>
    !c.el.contains(el) && !el.contains(c.el) &&
    (c.backdrop ? !opaque : (c.l < rect.right + sx && c.r > rect.left + sx && c.t < rect.bottom + sy && c.b > rect.top + sy)));
  const blended = (el) => { for (let n = el; n; n = n.parentElement) if (getComputedStyle(n).mixBlendMode !== 'normal') return true; return false; };

  // Report one record per text element that is ON SCREEN right now. The caller scrolls through the
  // page and merges the records, so each element is judged in a state a visitor can actually see
  // (scroll-linked fades are settled when the text is in view, not at the top of the page).
  window.__cids = window.__cids || new WeakMap();   // WeakMap has no .size, so keep a separate counter
  window.__cidn = window.__cidn || 0;
  const records = [];
  for (const el of document.querySelectorAll('body *')) {
    const hasText = Array.from(el.childNodes).some((n) => n.nodeType === 3 && n.textContent.trim());
    if (!hasText) continue;
    const cs = getComputedStyle(el);
    const r = el.getBoundingClientRect();
    if (cs.display === 'none' || cs.visibility === 'hidden' || r.width === 0 || r.height === 0) continue;
    if (r.bottom < 0 || r.top > vh || r.right < 0 || r.left > vw) continue;
    if (!window.__cids.has(el)) window.__cids.set(el, ++window.__cidn);
    const id = window.__cids.get(el);
    const op = opacityChain(el);
    if (op < 0.05) { records.push({ id, state: 'hidden' }); continue; }
    const fill = cs.webkitTextFillColor;
    if (blended(el)) { records.push({ id, state: 'unverified', reason: 'blend mode' }); continue; }
    if (rgba(fill)[3] === 0) { records.push({ id, state: 'unverified', reason: 'transparent text fill' }); continue; }
    const info = background(el);
    if (!info) { records.push({ id, state: 'unverified', reason: 'image, gradient or pseudo-element fill on an ancestor' }); continue; }
    if (behind(el, r, info.opaque)) { records.push({ id, state: 'unverified', reason: 'another element paints behind it' }); continue; }
    const bg = info.rgb;
    const fgc = rgba(fill || cs.color); fgc[3] *= op;
    const fg = over(fgc, bg);
    const l1 = lum(fg), l2 = lum(bg);
    const ratio = (Math.max(l1, l2) + 0.05) / (Math.min(l1, l2) + 0.05);
    const size = parseFloat(cs.fontSize), weight = parseInt(cs.fontWeight, 10) || 400;
    const large = size >= 24 || (size >= 18.66 && weight >= 700);
    records.push({ id, state: 'measured', ratio, need: large ? 3 : 4.5, size, tag: el.tagName.toLowerCase(),
                   sample: (el.textContent || '').trim().slice(0, 50), fg: fg.map(Math.round), bg: bg.map(Math.round) });
  }
  return records;
}
"""

OVERFLOW_JS = r"""
() => {
  const w = window.innerWidth;
  const over = Array.from(document.querySelectorAll('body *')).filter((e) => {
    const r = e.getBoundingClientRect(); const cs = getComputedStyle(e);
    return r.width > 0 && cs.position !== 'fixed' && r.right > w + 1;
  }).slice(0, 5).map((e) => e.tagName.toLowerCase() + (typeof e.className === 'string' && e.className ? '.' + e.className.trim().split(/\s+/)[0] : ''));
  return { scrollWidth: document.documentElement.scrollWidth, innerWidth: w, overflows: document.documentElement.scrollWidth > w + 1, offenders: over };
}
"""

SNAP = r"""
const snap = (el) => { const cs = getComputedStyle(el); return {
  outline: cs.outlineStyle + ' ' + cs.outlineWidth, outlineVisible: cs.outlineStyle !== 'none' && parseFloat(cs.outlineWidth) > 0,
  shadow: cs.boxShadow, bg: cs.backgroundColor, border: cs.borderTopColor + cs.borderTopWidth, deco: cs.textDecorationLine, color: cs.color, filter: cs.filter }; };
"""

FOCUSABLES_JS = SNAP + r"""
() => {
  const sel = 'a[href], button, input:not([type=hidden]), select, textarea, summary, [tabindex]';
  const items = [];
  Array.from(document.querySelectorAll(sel)).forEach((el) => {
    const cs = getComputedStyle(el); const r = el.getBoundingClientRect();
    if (el.disabled || el.tabIndex < 0 || cs.display === 'none' || cs.visibility === 'hidden' || r.width === 0) return;
    el.setAttribute('data-evalid', String(items.length));
    items.push({ id: items.length, tag: el.tagName.toLowerCase(), text: (el.textContent || el.getAttribute('aria-label') || '').trim().slice(0, 40), snap: snap(el) });
  });
  return items;
}
"""

ACTIVE_JS = SNAP + r"""
() => { const el = document.activeElement; if (!el || el === document.body || !el.hasAttribute('data-evalid')) return null;
  return { id: +el.getAttribute('data-evalid'), snap: snap(el) }; }
"""

MOTION_START_JS = r"""
() => { const els = Array.from(document.querySelectorAll('body *')).slice(0, 1500); window.__els = els;
  window.__s0 = els.map((e) => { const r = e.getBoundingClientRect(); return [r.left, r.top, r.width, r.height, getComputedStyle(e).transform]; }); return els.length; }
"""

MOTION_END_JS = r"""
() => { const moved = [];
  window.__els.forEach((e, i) => { const r = e.getBoundingClientRect(); const a = window.__s0[i]; const t = getComputedStyle(e).transform;
    if (Math.abs(r.left - a[0]) > 0.5 || Math.abs(r.top - a[1]) > 0.5 || Math.abs(r.width - a[2]) > 0.5 || t !== a[4])
      moved.push(e.tagName.toLowerCase() + (typeof e.className === 'string' && e.className ? '.' + e.className.trim().split(/\s+/)[0] : '')); });
  return moved.slice(0, 8); }
"""

INFINITE_ANIMATIONS_JS = r"""
() => document.getAnimations().filter((a) => a.playState === 'running' && a.effect && a.effect.getTiming().iterations === Infinity)
  .map((a) => (a.animationName || a.transitionProperty || 'animation') + ' on ' + ((a.effect.target && a.effect.target.tagName || '').toLowerCase()))
"""

VISIBLE_TEXT_JS = r"""
() => { let visible = 0;
  for (const el of document.querySelectorAll('body *')) {
    const own = Array.from(el.childNodes).filter((n) => n.nodeType === 3).map((n) => n.textContent.trim()).join('').length;
    if (!own) continue;
    let op = 1; for (let n = el; n; n = n.parentElement) op *= parseFloat(getComputedStyle(n).opacity);
    const cs = getComputedStyle(el); const r = el.getBoundingClientRect();
    if (cs.display !== 'none' && cs.visibility !== 'hidden' && op >= 0.05 && r.width > 0 && r.height > 0) visible += own;
  }
  return { visible, total: (document.body.innerText || '').length }; }
"""

# A word that the browser splits across two lines at a place a reader would not expect, such as a long
# email address broken by `overflow-wrap: anywhere`. Reads the rendered line boxes of every word, so it
# sees what a screenshot shows, which a stylesheet search cannot. Breaks that are legitimate are ignored:
# after a hyphen, dash, soft hyphen or slash; where the author asked for `hyphens: auto`; in text that
# cannot wrap (`nowrap`, `pre`); and in scripts written without spaces, where a "word" is a whole sentence.
WORD_BREAK_JS = r"""
() => {
  const SKIP = new Set(['SCRIPT', 'STYLE', 'NOSCRIPT', 'TEMPLATE', 'TITLE', 'TEXTAREA', 'OPTION']);
  const NOSPACE = /[฀-໿က-႟ក-៿⺀-鿿ꥠ-꥿가-퟿豈-﫿぀-ヿ]/;
  const LEGIT = '-‐‑‒–—­/';
  const lines = (rects) => {
    const tops = [];
    for (const r of rects) {
      if (r.width === 0 && r.height === 0) continue;
      if (!tops.some((t) => Math.abs(t - r.top) <= r.height * 0.5)) tops.push(r.top);
    }
    return tops.length;
  };
  const broken = [], seen = new Set();
  let checked = 0;
  const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  for (let node; (node = walker.nextNode()) && checked < 8000;) {
    const el = node.parentElement;
    if (!el || SKIP.has(el.tagName)) continue;
    const cs = getComputedStyle(el);
    if (cs.display === 'none' || cs.visibility === 'hidden' || cs.writingMode !== 'horizontal-tb') continue;
    if (cs.whiteSpace === 'nowrap' || cs.whiteSpace === 'pre' || cs.hyphens === 'auto') continue;
    const box = el.getBoundingClientRect();
    if (box.width === 0 || box.height === 0) continue;
    const re = /\S+/g;
    let m;
    while ((m = re.exec(node.nodeValue))) {
      const word = m[0];
      if (word.length < 3 || NOSPACE.test(word)) continue;
      checked++;
      const range = document.createRange();
      range.setStart(node, m.index);
      range.setEnd(node, m.index + word.length);
      if (lines(range.getClientRects()) < 2) continue;
      let bad = false, prevTop = null, prevMulti = false;
      for (let i = 0; i < word.length; i++) {
        range.setStart(node, m.index + i);
        range.setEnd(node, m.index + i + 1);
        const rs = range.getClientRects();
        if (!rs.length) continue;
        // When the browser hyphenates at a soft hyphen it reports two boxes for the characters beside the break:
        // the inserted hyphen on the old line and the glyph on the new one. Read the glyph (last box) and treat
        // a break beside such a character as the hyphenation it is.
        const last = rs[rs.length - 1], multi = rs.length > 1;
        if (prevTop !== null && Math.abs(last.top - prevTop) > last.height * 0.5
            && !LEGIT.includes(word[i - 1]) && word[i] !== '­' && !multi && !prevMulti) bad = true;
        prevTop = last.top;
        prevMulti = multi;
      }
      if (bad && !seen.has(word)) {
        seen.add(word);
        broken.push({ word: word.slice(0, 48), where: el.tagName.toLowerCase() +
          (typeof el.className === 'string' && el.className ? '.' + el.className.trim().split(/\s+/)[0] : '') });
      }
    }
  }
  return { checked, broken: broken.slice(0, 12) };
}
"""


# --------------------------------------------------------------------------
# Result helpers.
# --------------------------------------------------------------------------
def check(id_: str, status: str, detail: str, **extra) -> dict:
    return {"id": id_, "status": status, "detail": detail, **extra}


def evaluate_word_breaks(width: int, found: dict) -> dict:
    """Turn the in-page word measurements into one check. A warning, never a blocker: it is a heuristic."""
    broken = found["broken"]
    if not broken:
        return check(f"word-break-{width}", "pass",
                     f"No word is split mid-word at {width}px ({found['checked']} words checked).")
    shown = ", ".join(f"\"{b['word']}\" in {b['where']}" for b in broken[:4])
    more = f" and {len(broken) - 4} more" if len(broken) > 4 else ""
    return check(f"word-break-{width}", "warn",
                 f"{len(broken)} word(s) split across lines at {width}px (heuristic; breaks at hyphens, "
                 f"slashes and in unspaced scripts are ignored): {shown}{more}.",
                 words=[b["word"] for b in broken])


def evaluate_semantics(sem: dict) -> list[dict]:
    """Turn raw semantic data into checks. Pure, so it is unit-testable."""
    out = []
    out.append(check("lang", "pass" if sem["lang"] else "fail",
                     f"lang={sem['lang']!r}" if sem["lang"] else "The <html> element has no lang attribute."))
    out.append(check("title", "pass" if sem["title"] else "fail",
                     f"title={sem['title']!r}" if sem["title"] else "The page has no <title>."))
    out.append(check("viewport-meta", "pass" if sem["viewportMeta"] else "fail",
                     "Viewport meta present." if sem["viewportMeta"] else "No viewport meta tag, so mobile layout is not controlled."))
    n = sem["h1Count"]
    out.append(check("h1", "pass" if n == 1 else "fail" if n == 0 else "warn",
                     {0: "No visible <h1>."}.get(n, "Exactly one <h1>." if n == 1 else f"{n} visible <h1> elements.")))
    out.append(check("heading-order", "warn" if sem["headingSkips"] else "pass",
                     "Skipped levels: " + ", ".join(sem["headingSkips"]) if sem["headingSkips"] else "No skipped heading levels."))
    out.append(check("main-landmark", "pass" if sem["main"] else "warn",
                     "A <main> landmark exists." if sem["main"] else "No <main> landmark."))
    for id_, key, label in (("img-alt", "imagesWithoutAlt", "image(s) without an alt attribute"),
                            ("control-names", "unnamedControls", "link(s) or button(s) with no accessible name"),
                            ("form-labels", "unlabeledFields", "form field(s) with no label"),
                            ("placeholder-links", "placeholderLinks", "link(s) with a missing, '#', or javascript: href")):
        items = sem[key]
        out.append(check(id_, "fail" if items and id_ != "placeholder-links" else "warn" if items else "pass",
                         f"{len(items)} {label}: {', '.join(items[:5])}" if items else f"No {label}."))
    out.append(check("tabindex", "warn" if sem["positiveTabindex"] else "pass",
                     f"{sem['positiveTabindex']} element(s) use a positive tabindex." if sem["positiveTabindex"]
                     else "No positive tabindex values."))
    dims = sem["imagesWithoutDimensions"]
    out.append(check("image-dimensions", "warn" if dims else "pass",
                     f"{dims} of {sem['imageCount']} image(s) have no width/height attributes (layout shift risk; heuristic)."
                     if dims else "All images declare dimensions."))
    return out


def summarize_contrast(observations: dict) -> dict:
    """Merge per-scroll-position records into one verdict per text element.

    An element fails only if it fails in every on-screen state that could be measured, so a
    fade-in that is settled while the text is in view does not count against the site, while
    genuinely low-contrast text (which fails in every state) does.
    """
    checked = unverified = hidden = 0
    reasons: dict = {}
    groups: dict = {}
    for records in observations.values():
        measured = [r for r in records if r["state"] == "measured"]
        if measured:
            best = max(measured, key=lambda r: r["ratio"])
            checked += 1
            if best["ratio"] < best["need"]:
                key = (tuple(best["fg"]), tuple(best["bg"]), best["need"])
                group = groups.setdefault(key, {"count": 0, "ratio": round(best["ratio"], 2), "need": best["need"],
                                                "size": best["size"], "tag": best["tag"], "sample": best["sample"],
                                                "fg": best["fg"], "bg": best["bg"]})
                group["count"] += 1
        elif any(r["state"] == "unverified" for r in records):
            unverified += 1
            reason = next(r.get("reason", "unknown") for r in records if r["state"] == "unverified")
            reasons[reason] = reasons.get(reason, 0) + 1
        else:
            hidden += 1
    failures = sorted(groups.values(), key=lambda g: -g["count"])[:12]
    return {"checked": checked, "unverified": unverified, "unverifiedReasons": reasons,
            "hiddenAtCapture": hidden, "failures": failures}


def measure_contrast(page, max_steps: int = 60) -> dict:
    """Scroll down the page, recording on-screen text at each stop, then summarize."""
    height = page.evaluate("document.documentElement.scrollHeight")
    viewport = page.evaluate("window.innerHeight")
    stride = max(int(viewport * 0.5), int(height / max_steps))
    observations: dict = {}
    y = 0
    while True:
        page.evaluate(f"window.scrollTo(0, {y})")
        page.wait_for_timeout(350)
        for record in page.evaluate(CONTRAST_JS):
            if not isinstance(record.get("id"), int):  # a missing id would silently merge every element into one
                raise ValueError(f"contrast record without a usable id: {record}")
            observations.setdefault(record["id"], []).append(record)
        if y + viewport >= height - 2:
            break
        y += stride
    page.evaluate("window.scrollTo(0, 0)")
    return summarize_contrast(observations)


def evaluate_contrast(c: dict) -> dict:
    fails = c["failures"]
    total = sum(f["count"] for f in fails)
    why = ", ".join(f"{n} {r}" for r, n in sorted(c.get("unverifiedReasons", {}).items(), key=lambda kv: -kv[1]))
    note = (f" {c['unverified']} element(s) could not be measured ({why})." if why
            else f" {c['unverified']} element(s) could not be measured.") if c["unverified"] else ""
    if total:
        worst = "; ".join(f"{f['ratio']}:1 (needs {f['need']}) on '{f['sample']}'" for f in fails[:3])
        return check("contrast", "fail", f"{total} of {c['checked']} measured text elements fail WCAG contrast. {worst}.{note}",
                     failures=fails)
    status = "pass" if c["checked"] else "warn"
    return check("contrast", status, f"{c['checked']} measured text elements meet WCAG contrast.{note}" if c["checked"]
                 else "No measurable text found." + note, failures=[])


def focus_indicator(before: dict, after: dict) -> bool:
    """Whether focusing an element visibly changes how it looks (heuristic)."""
    if after["outlineVisible"] and (not before["outlineVisible"] or before["outline"] != after["outline"]):
        return True
    return any(before[k] != after[k] for k in ("shadow", "bg", "border", "deco", "color", "filter"))


def evaluate_focus(stops: list[dict]) -> dict:
    if not stops:
        return check("focus-visible", "warn", "No keyboard-focusable elements were reached with Tab.")
    missing = [s for s in stops if not s["indicator"]]
    names = ", ".join(f"{s['tag']} '{s['text']}'" for s in missing[:5])
    if len(missing) == len(stops):
        return check("focus-visible", "fail", f"None of {len(stops)} tab stops show a visible focus change (heuristic). {names}")
    if missing:
        return check("focus-visible", "warn", f"{len(missing)} of {len(stops)} tab stops show no visible focus change (heuristic): {names}")
    return check("focus-visible", "pass", f"All {len(stops)} tab stops change appearance when focused (heuristic).")


def find_blockers(checks: list[dict]) -> list[str]:
    """The rubric's automatically detectable critical blockers."""
    by = {c["id"]: c for c in checks}
    blockers = []
    if by.get("load", {}).get("status") == "fail":
        blockers.append("The page failed to load.")
    if by.get("page-errors", {}).get("status") == "fail":
        blockers.append("Uncaught JavaScript error on load.")
    if by.get("overflow-320", {}).get("status") == "fail":
        blockers.append("Sideways scrolling at 320px width.")
    if by.get("no-js-content", {}).get("status") == "fail":
        blockers.append("Most content is invisible without JavaScript.")
    if by.get("focus-visible", {}).get("status") == "fail":
        blockers.append("No keyboard-visible focus indicator.")
    return blockers


# --------------------------------------------------------------------------
# Browser driver.
# --------------------------------------------------------------------------
def serve(directory: Path):
    class Quiet(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *args):
            pass

    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Quiet, directory=str(directory)))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server, f"http://127.0.0.1:{server.server_address[1]}"


def scroll_through(page) -> None:
    """Scroll down and back so reveal-on-scroll content shows before measuring."""
    height = page.evaluate("document.documentElement.scrollHeight")
    y = 0
    while y < height:
        page.evaluate(f"window.scrollTo(0, {y})")
        page.wait_for_timeout(180)
        y += 600
    page.wait_for_timeout(500)
    page.evaluate("window.scrollTo(0, 0)")
    page.wait_for_timeout(300)


def run_checks(url: str, out: Path, browser) -> dict:
    checks: list[dict] = []
    metrics: dict = {}
    screenshots: list[str] = []
    (out / "screens").mkdir(parents=True, exist_ok=True)
    base = f"{urlparse(url).scheme}://{urlparse(url).netloc}"

    def step(id_: str, fn):
        try:
            result = fn()
            if result:
                checks.extend(result if isinstance(result, list) else [result])
        except Exception as exc:  # one broken step must not hide the others
            checks.append(check(id_, "warn", f"Could not run this check: {type(exc).__name__}: {str(exc)[:160]}"))

    # --- Main load at desktop width: errors, semantics, contrast, focus, links, weight. ---
    ctx = browser.new_context(viewport={"width": 1440, "height": 900})
    page = ctx.new_page()
    console_errors, page_errors, failed, sizes = [], [], [], []
    page.on("console", lambda m: m.type == "error" and console_errors.append(m.text[:160]))
    page.on("pageerror", lambda e: page_errors.append(str(e)[:160]))
    # Browsers abort media and prefetch requests on purpose (ERR_ABORTED); that is not a site fault.
    page.on("requestfailed", lambda r: "ERR_ABORTED" in (r.failure or "") or failed.append(r.url[:160]))

    def on_response(resp):
        if resp.status >= 400:
            failed.append(f"{resp.status} {resp.url[:140]}")
        try:
            size = int(resp.headers.get("content-length") or len(resp.body()))
            sizes.append((size, resp.url))
        except Exception:
            pass

    page.on("response", on_response)
    try:
        resp = page.goto(url, wait_until="load", timeout=30000)
        checks.append(check("load", "pass" if resp and resp.status < 400 else "fail",
                            f"HTTP {resp.status}" if resp else "No response."))
    except Exception as exc:
        checks.append(check("load", "fail", f"Page did not load: {str(exc)[:160]}"))
        ctx.close()
        return {"checks": checks, "metrics": metrics, "screenshots": screenshots, "blockers": find_blockers(checks)}

    page.wait_for_timeout(1200)
    scroll_through(page)
    checks.append(check("console-errors", "fail" if console_errors else "pass",
                        f"{len(console_errors)} console error(s): {'; '.join(console_errors[:3])}" if console_errors
                        else "No console errors."))
    checks.append(check("page-errors", "fail" if page_errors else "pass",
                        f"{len(page_errors)} uncaught error(s): {'; '.join(page_errors[:3])}" if page_errors
                        else "No uncaught errors."))
    checks.append(check("failed-requests", "fail" if failed else "pass",
                        f"{len(failed)} failed request(s): {'; '.join(failed[:3])}" if failed else "No failed requests."))

    sem = page.evaluate(SEMANTICS_JS)
    metrics.update({"text_length": sem["textLength"], "web_fonts_loaded": sem["fonts"]})
    step("semantics", lambda: evaluate_semantics(sem))
    step("contrast", lambda: evaluate_contrast(measure_contrast(page)))

    def focus():
        items = page.evaluate(FOCUSABLES_JS)
        by_id = {i["id"]: i for i in items}
        stops, seen = [], set()
        for _ in range(min(30, len(items) + 2)):
            page.keyboard.press("Tab")
            active = page.evaluate(ACTIVE_JS)
            if not active:
                if stops:
                    break
                continue
            if active["id"] in seen:
                break
            seen.add(active["id"])
            item = by_id[active["id"]]
            stops.append({"tag": item["tag"], "text": item["text"],
                          "indicator": focus_indicator(item["snap"], active["snap"])})
        return evaluate_focus(stops)

    step("focus-visible", focus)

    def links():
        bad, checked = [], 0
        for href in dict.fromkeys(sem["hrefs"]):
            if not href or href.startswith(("mailto:", "tel:", "javascript:")) or href == "#":
                continue
            if href.startswith("#"):
                checked += 1
                if href[1:] not in sem["ids"]:
                    bad.append(f"{href} (no element with that id)")
                continue
            target = urljoin(url, href)
            if not target.startswith(base):
                continue
            checked += 1
            r = page.request.get(target.split("#")[0])
            if r.status >= 400:
                bad.append(f"{href} (HTTP {r.status})")
            if len(bad) + checked > 80:
                break
        return check("links-valid", "fail" if bad else "pass",
                     f"{len(bad)} of {checked} internal link(s) are broken: {'; '.join(bad[:5])}" if bad
                     else f"All {checked} internal link(s) resolve.")

    step("links-valid", links)

    total_bytes = sum(s for s, _ in sizes)
    metrics.update({"requests": len(sizes), "transfer_bytes": total_bytes,
                    "largest_asset": max(sizes)[1].split("/")[-1][:60] if sizes else None})
    checks.append(check("page-weight", "warn" if total_bytes > HEAVY_PAGE_BYTES else "pass",
                        f"{total_bytes / 1e6:.2f} MB across {len(sizes)} requests"
                        + (" (over about 2.5 MB; heuristic)." if total_bytes > HEAVY_PAGE_BYTES else ".")))
    ctx.close()

    # --- Overflow and screenshots at three widths. ---
    for width in WIDTHS:
        c = browser.new_context(viewport={"width": width, "height": 900})
        p = c.new_page()
        p.goto(url, wait_until="load", timeout=30000)
        p.wait_for_timeout(1000)
        scroll_through(p)
        o = p.evaluate(OVERFLOW_JS)
        checks.append(check(f"overflow-{width}", "fail" if o["overflows"] else "pass",
                            f"Page is {o['scrollWidth']}px wide in a {o['innerWidth']}px viewport. Offenders: {', '.join(o['offenders']) or 'unknown'}."
                            if o["overflows"] else f"No sideways scrolling at {width}px."))
        try:
            checks.append(evaluate_word_breaks(width, p.evaluate(WORD_BREAK_JS)))
        except Exception as exc:  # one broken check must not hide the others
            checks.append(check(f"word-break-{width}", "warn",
                                f"Could not run this check: {type(exc).__name__}: {str(exc)[:160]}"))
        name = f"screens/{width}.png"
        p.screenshot(path=str(out / name), full_page=True)
        screenshots.append(name)
        if width == 1440:
            height = p.evaluate("document.documentElement.scrollHeight")
            for i, frac in enumerate((0, 0.25, 0.5, 0.75, 1)):
                p.evaluate(f"window.scrollTo(0, {int(max(0, height - 900) * frac)})")
                p.wait_for_timeout(700)
                frame = f"screens/frame-{i}.png"
                p.screenshot(path=str(out / frame))
                screenshots.append(frame)
        c.close()

    # --- Phone: touch target size. ---
    def touch():
        c = browser.new_context(viewport=PHONE, is_mobile=True, has_touch=True)
        p = c.new_page()
        p.goto(url, wait_until="load", timeout=30000)
        p.wait_for_timeout(800)
        small = p.evaluate(r"""() => Array.from(document.querySelectorAll('a[href], button, input:not([type=hidden]), select, textarea, [role=button]'))
          .filter((e) => { const cs = getComputedStyle(e); const r = e.getBoundingClientRect();
            return cs.display !== 'none' && cs.visibility !== 'hidden' && r.width > 0 && cs.display !== 'inline' && (r.width < 23.5 || r.height < 23.5); })
          .slice(0, 8).map((e) => e.tagName.toLowerCase() + ' ' + Math.round(e.getBoundingClientRect().width) + 'x' + Math.round(e.getBoundingClientRect().height))""")
        c.close()
        return check("touch-targets", "warn" if small else "pass",
                     f"{len(small)} control(s) smaller than 24x24 CSS px on a phone (WCAG 2.2 minimum; heuristic): {', '.join(small[:4])}"
                     if small else "No block-level controls under 24x24 CSS px on a phone.")

    step("touch-targets", touch)

    # --- JavaScript disabled: is the content still there? ---
    def no_js():
        c = browser.new_context(viewport={"width": 1440, "height": 900}, java_script_enabled=False)
        p = c.new_page()
        p.goto(url, wait_until="load", timeout=30000)
        p.wait_for_timeout(600)
        off = p.evaluate(VISIBLE_TEXT_JS)
        c.close()
        total = max(sem["textLength"], 1)
        ratio = off["visible"] / total
        metrics["visible_text_ratio_without_js"] = round(ratio, 2)
        status = "fail" if ratio < 0.5 else "warn" if ratio < 0.9 else "pass"
        return check("no-js-content", status,
                     f"{ratio:.0%} of the page's text is visible with JavaScript off"
                     + (" (content is hidden until scripts run)." if status != "pass" else "."))

    step("no-js-content", no_js)

    # --- Reduced motion: does anything keep moving? ---
    def reduced():
        c = browser.new_context(viewport={"width": 1440, "height": 900}, reduced_motion="reduce")
        p = c.new_page()
        p.goto(url, wait_until="load", timeout=30000)
        p.wait_for_timeout(1500)
        infinite = p.evaluate(INFINITE_ANIMATIONS_JS)
        smooth = p.evaluate("getComputedStyle(document.documentElement).scrollBehavior") == "smooth"
        p.evaluate(MOTION_START_JS)
        p.wait_for_timeout(1200)
        moved = p.evaluate(MOTION_END_JS)
        c.close()
        return [
            check("reduced-motion-animations", "fail" if infinite else "pass",
                  f"{len(infinite)} infinite animation(s) still running with reduced motion on: {', '.join(infinite[:3])}"
                  if infinite else "No infinite animations run with reduced motion on."),
            check("reduced-motion-movement", "warn" if moved else "pass",
                  f"{len(moved)} element(s) moved on their own with reduced motion on (heuristic): {', '.join(moved[:4])}"
                  if moved else "Nothing moved on its own with reduced motion on."),
            check("smooth-scroll-reduced", "warn" if smooth else "pass",
                  "scroll-behavior is still smooth with reduced motion on." if smooth
                  else "scroll-behavior is not smooth with reduced motion on."),
        ]

    step("reduced-motion", reduced)

    return {"checks": checks, "metrics": metrics, "screenshots": screenshots, "blockers": find_blockers(checks)}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("target", help="a directory containing index.html, or an http(s) URL")
    ap.add_argument("--out", type=Path, default=Path("evals/out/site-check"), help="output directory")
    ap.add_argument("--page", default="index.html", help="page to test inside a directory (default index.html)")
    args = ap.parse_args(argv)

    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        sys.exit("Playwright is required: pip install playwright && python3 -m playwright install chromium")

    server = None
    if args.target.startswith(("http://", "https://")):
        url = args.target
    else:
        root = Path(args.target)
        if not (root / args.page).is_file():
            sys.exit(f"{root / args.page} not found")
        server, base = serve(root)
        url = f"{base}/{args.page}"

    args.out.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        result = run_checks(url, args.out, browser)
        browser.close()
    if server:
        server.shutdown()
        server.server_close()

    result["target"] = args.target
    (args.out / "site-check.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    counts = {s: sum(c["status"] == s for c in result["checks"]) for s in ("pass", "warn", "fail")}
    for c in result["checks"]:
        if c["status"] != "pass":
            print(f"[{c['status'].upper():4}] {c['id']}: {c['detail']}")
    print(f"\n{counts['pass']} passed, {counts['warn']} warnings, {counts['fail']} failed")
    if result["blockers"]:
        print("CRITICAL BLOCKERS:\n  - " + "\n  - ".join(result["blockers"]))
    print(f"Wrote {args.out / 'site-check.json'} and {len(result['screenshots'])} screenshots.")
    return 1 if result["blockers"] else 0


if __name__ == "__main__":
    sys.exit(main())
