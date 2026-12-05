# Art direction

Use this when the creative-direction brief needs concrete choices: which typefaces, how to make type the main visual, and how to build a visual language when there is no photography to lean on. Pair it with [typography](typography.md) (loading, scales, multilingual layout) and the [design tokens](templates/tokens.css).

These are starting points to test in the brief and judge against the rendered result. They are not a verdict on taste, and none of them replaces the project's own big idea.

## Choose type for the concept

Ask three questions before opening a font library:

1. **What should the type feel like in one word?** (Calm, warm, exact, loud, literary.) Pick the typeface from that word, not from a list of popular fonts.
2. **What is its job?** Display type needs character at large sizes. Body type needs legibility at small ones, and long reading needs generous spacing and a steady rhythm. One face rarely does both well, but a well-made variable family can.
3. **Which scripts must it set?** Check glyph coverage for every language the site presents, including accented Latin, Arabic, and numerals, before committing.

Limit the project to two families, a display face and a text face, plus an optional monospace. A single family used across a wide range of sizes and weights is often stronger than two that compete.

## The common picks, and how to leave them

**These are the faces generated sites converge on. Do not start here.** In the [pilot](https://github.com/ibaurr/world-class-website-design/blob/main/evals/pilots/studio-portfolio/README.md), two independent builds of one brief chose the same families, and two of the three were on the list that used to open this section. Against the 1,961 families in the Google Fonts catalogue, Instrument Serif ranks 51, Fraunces 61, and Geist 77 (metadata read on 2026-12-01). A short closed list only reinforces a default.

Deal from the wider verified pool instead: run `python3 <skill>/scripts/diverge.py` and follow [diverging from the defaults](divergence.md). Use a row below only when the project's concept earns it, and write down what it gains over the alternatives you were dealt.

Every Google Fonts family below is listed under the SIL Open Font License on Google Fonts' attribution page, which allows commercial use and self-hosting. Confirm on each font's page before relying on it, and ship the license with any font files you redistribute. I did not verify licenses for fonts that are not listed here, so check those yourself.

| Pairing | Feels like | Suits | Notes |
| --- | --- | --- | --- |
| **Instrument Serif** (display) with **Geist** (text) | Editorial, calm, contemporary | Studios, publishers, portfolios | Instrument Serif is designed for display sizes; check its available styles before using it small. |
| **Fraunces** (display) with **Geist** (text) | Warm, soft, characterful | Food, craft, hospitality, nonprofits | Fraunces is a variable font with an optical-size axis; check the specimen for the other axes before using them. |
| **Fraunces** alone | A single literary voice | Essays, books, editorial sites | Use the optical-size axis so small text and large headlines each get the right drawing. |
| **Geist** alone | Neutral, exact | Developer tools, documentation, restrained products | Build hierarchy from size, weight, and spacing, since there is no contrast between families. |
| A family from **Fontshare** (for example General Sans, Satoshi, or Clash Display; confirm they are still offered) | Modern, geometric or grotesque | Product and brand sites wanting a less common sans | Fontshare fonts are free for commercial use under the foundry's own license, which restricts redistribution. Read the license file in each download. |

For Arabic, pick the face for the job and check Latin coverage if the text is mixed:

| Face | Feels like | Suits |
| --- | --- | --- |
| **IBM Plex Sans Arabic** | Neutral, clear | Interface text and body copy |
| **Noto Naskh Arabic** | Traditional, readable | Long-form reading |
| **Readex Pro** | Friendly, even | Interface and headlines |
| **Tajawal** | Clean, low contrast | Interface and short text |

When an Arabic face is paired with a Latin face, match their apparent size and weight by eye, since the same font size can look noticeably different between scripts.

## Make type the main visual

- **Scale contrast.** As a rough rule of thumb, a display size around four times the body size or more tends to read as a deliberate hierarchy rather than an accident. Use the `--step-display` and `--step-5` tokens, and let one element per screen be oversized.
- **Tighten large type and open small type.** Display text usually wants tight tracking and leading (`--tracking-display`, `--leading-tight`). Small uppercase labels want the opposite (`--tracking-label`).
- **Contrast within a family.** Roman against italic, light against bold, or serif against sans gives emphasis without adding color.
- **Numerals and glyphs as graphics.** A large numeral or a single letterform can carry a section, and it stays real, readable text.
- **Asymmetry and bleed.** Let type sit off-grid or run past an edge, but keep the real text in the document so it can be read, selected, and translated.

```css
.display {
  font-family: var(--font-display);
  font-size: var(--step-display);
  line-height: var(--leading-tight);
  letter-spacing: var(--tracking-display);
  text-wrap: balance;            /* ignored where unsupported; nothing breaks */
  font-optical-sizing: auto;
}
.label {
  font: 500 var(--step--1) / 1 var(--font-text);
  text-transform: uppercase;
  letter-spacing: var(--tracking-label);
}
.figures { font-variant-numeric: tabular-nums lining-nums; }
```

**Do not carry these treatments into Arabic or other connected scripts.** Letter-spacing breaks the joins between letters, and uppercase does not exist there. Reset both for those scripts, and set tight leading more carefully, since Arabic has taller marks above and below the line.

## Build a visual language without photography

When the brief supplies no photographs, screenshots, or illustrations, do not invent any. Fake product shots, fake faces, and fake customer logos are fabricated proof. Build the visual language from what you can honestly make:

1. **Constrain first.** Choose two or three hues plus neutrals, one shape language (rounded, angular, or ruled), and one treatment. Consistency is what makes it look art-directed.
2. **Type and layout as imagery.** Large type, numerals, rules, and grids can carry a page by themselves.
3. **Geometry and diagrams from real facts.** SVG shapes, line drawings, timelines, and diagrams built from the content the brief provides explain something and decorate at the same time.
4. **Texture and tone.** Film grain, duotone, gradient meshes, and dot patterns add depth with no image files. See the [procedural texture recipe](recipes/procedural-texture.md), and the [shader background recipe](recipes/shader-background.md) for animated atmosphere.
5. **Label placeholders honestly.** If a real image is needed later, reserve a correctly proportioned box with a plain caption such as "Photograph to come". Never use lorem ipsum, stock-looking people, or a mock-up presented as the real thing.

When real assets do exist, give them one shared treatment so unrelated sources read as a set: a consistent crop and aspect ratio, one grade (a duotone is the quickest), and a little grain. Art-direct crops per breakpoint with `<picture>`, serve modern formats, and set `width` and `height`.

Avoid generic AI-generated imagery unless the client supplied it and holds the rights. It tends to look the same across projects, which works against the "give every project its own identity" principle.

## Color

Use the roles in [`tokens.css`](templates/tokens.css) (background, surface, ink, muted ink, line, accent) so a re-brand changes one block. Start from a neutral ramp tinted toward the brand hue, add one accent, and check contrast for body text, muted text, accent text, and borders that are the only cue. Decide the dark mode on purpose, not by inversion.

## Review checklist

- Does the type choice come from the project's one-word feel, not from habit?
- Is there one clear typographic hero per screen, and a clear hierarchy beneath it?
- Do all supported scripts render correctly, with no letter-spacing or uppercase applied to Arabic?
- Is there a single treatment tying the imagery or texture together?
- Is every visual either real, honestly built, or honestly labelled as a placeholder?
- Does the visual language still work at 320px and with reduced motion?
