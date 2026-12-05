# Creative-direction brief

Fill this in before building. Keep it short and specific. It exists so the rendered result can be judged against it, not to decorate the plan. Delete a line only if it truly does not apply, and say so.

## Project

- **What it is and who it is for:**
- **Primary task or conversion:**
- **Must keep (redesigns): content, routes, integrations, working behavior:**
- **Constraints: stack, languages, deadline, performance or accessibility targets:**

## Direction

Ambition level: <restrained | expressive | experimental> — <one-line reason>

Big idea: This site feels like ___ because ___.

Signature moment: <trigger / change / timing / reduced-motion alternative / mobile alternative / performance budget>
(Required for expressive and experimental projects. One, or two at most. See [creative ambition](../creative-ambition.md).)

Directions considered (at least three that differ in type, colour, and composition, from `python3 <skill>/scripts/diverge.py`, run without `--seed`, or by hand; see [diverging from the defaults](../divergence.md)), seed <number> (every seed in `deals.jsonl`, re-deals included):
1. <one line>
2. <one line>
3. <one line>

Assigned direction: <letter>. Override: <none, or which axis, which direction it came from, and the brief requirement the assigned one failed>.

Obvious default I would have reached for: <fonts, palette, hero, section sequence>. Rejected or kept, and why: <one sentence, and what replaced it>.

- **Tone and voice:**
- **Visual concept, in one sentence:**
- **Where the big idea shows up (at least three of: typography, color, layout, imagery, motion, copy):**

## Typography

- **Display face, text face, and monospace face (if any), with where each comes from and its confirmed license:**
- **Scale and treatments:** which `--step-*` tokens, display tracking and leading, label style.
- **Scripts and directions** (Latin, Arabic, CJK, right-to-left), with glyph coverage checked:
- **Loading plan:** formats, subsetting, preloads, fallback metrics. See [typography](../typography.md) and [art direction](../art-direction.md).

## Color

- **Roles and values** (background, surface, ink, muted ink, line, strong line, accent, on-accent), light and dark:
- **Contrast checked for:** body text, muted text, accent text, borders that are the only cue.

## Layout and imagery

- **Grid, spacing scale, section rhythm:**
- **Imagery and art direction:** which real assets exist, their shared treatment, and what will be built from type, SVG, CSS, or procedural texture instead. Nothing fabricated.

## Motion system

- **Easing:** `--ease-out` for arrivals, `--ease-in-out` for large moves, `--ease-standard` for small changes. Any exception, and why:
- **Durations used** (`--dur-micro`, `--dur-ui`, `--dur-settle`, `--dur-reveal`, `--dur-scene`) and the stagger cap:
- **Recipes chosen** from the [recipe library](../recipes/README.md), and why each earns its place:
- **Reduced-motion alternative, mobile alternative:**

## Not provided, so not invented

List what the brief did not supply (customer logos, testimonials, statistics, awards, photography, screenshots), and what stands in for it.

## How the result will be judged

Three to five observable statements, for example: "the display type reads as the main visual at 1440 and 320", "the signature moment works with a keyboard and with reduced motion on", "no text invented beyond the provided facts".
