# Procedural texture

Four ways to give a site visual depth when there is no photography: film grain, a duotone image filter, a layered gradient mesh, and a dot pattern. All are CSS and one small SVG, with no image files and no JavaScript.

- **Demo:** [demos/procedural-texture.html](demos/procedural-texture.html)
- **Dependencies:** none
- **Verified:** Chromium, by `scripts/test_recipes.py` (grain does not block clicks, the duotone maps every pixel onto its two colors, the mesh and pattern render, no motion). Not tested in Safari or Firefox.

## When to use

- The brief supplies no photography or illustration, and you must not invent any. A consistent texture and color treatment carries the art direction instead.
- Unifying imagery from different sources: a duotone makes a mixed set look like one family.
- Adding warmth or tactility to a flat, digital-feeling layout.

## When not to use

- As a substitute for content. A texture does not explain anything.
- Over body text. Grain and patterns lower the legibility of whatever is behind them.
- On a restrained, task-focused page where plain surfaces are the right call.
- To fake a photograph. Do not paint something that pretends to be a product shot, a customer, or a place.

## Code

Markup (the grain overlay, the shared duotone filter, and an example of each use):

<!-- recipe:html -->
```html
<div class="grain" aria-hidden="true"></div>

<!-- One filter definition, reusable on any number of images. Dark tone to light tone: #12110f to #ff7a45. -->
<svg width="0" height="0" style="position:absolute" aria-hidden="true" focusable="false">
  <filter id="duotone-ember" color-interpolation-filters="sRGB">
    <feColorMatrix type="matrix" values="0.33 0.33 0.33 0 0  0.33 0.33 0.33 0 0  0.33 0.33 0.33 0 0  0 0 0 1 0"/>
    <feComponentTransfer>
      <feFuncR type="table" tableValues="0.07 1"/>
      <feFuncG type="table" tableValues="0.067 0.478"/>
      <feFuncB type="table" tableValues="0.059 0.271"/>
    </feComponentTransfer>
  </filter>
</svg>

<section class="mesh" id="hero">
  <h1>Texture without a photograph</h1>
  <p><a href="#image">Skip to the image</a></p>
</section>
<section id="image">
  <div class="frame">
    <img class="duotone" src="assets/sample.svg" alt="Abstract gradient with a pale circle, in two tones" width="1200" height="800">
  </div>
</section>
<section class="dots" id="pattern" aria-hidden="true" style="min-height: 10rem"></section>
```
<!-- /recipe:html -->

Styles:

<!-- recipe:css -->
```css
/* 1. Film grain: a tiny tiled noise image laid over the page. Decorative only. */
.grain {
  position: fixed; inset: 0; z-index: 50;
  pointer-events: none;                      /* never intercepts clicks */
  opacity: 0.1;
  background-image: url("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='200' height='200'><filter id='n'><feTurbulence type='fractalNoise' baseFrequency='.8' numOctaves='2' stitchTiles='stitch'/><feColorMatrix type='saturate' values='0'/></filter><rect width='100%' height='100%' filter='url(%23n)'/></svg>");
  background-size: 200px 200px;
}
@media (prefers-contrast: more) { .grain { display: none; } }  /* texture is noise to people who asked for clarity */

/* 2. Duotone: map an image's brightness onto two colors, so unrelated sources share one look. */
.duotone { display: block; width: 100%; height: auto; filter: url(#duotone-ember); }

/* 3. Gradient mesh: a few blurred color fields layered over a base. Soft, cheap, no image file. */
.mesh {
  background:
    radial-gradient(60% 50% at 20% 25%, rgb(255 122 69 / 0.55), transparent 70%),
    radial-gradient(50% 60% at 80% 30%, rgb(80 110 255 / 0.35), transparent 70%),
    radial-gradient(70% 60% at 50% 95%, rgb(255 200 120 / 0.28), transparent 70%),
    var(--color-bg, #12110f);
}

/* 4. Dot grid: a pattern from one gradient. Takes its color from the text color. */
.dots {
  background-image: radial-gradient(currentColor 1px, transparent 1.5px);
  background-size: 22px 22px;
  color: rgb(242 238 230 / 0.28);
}
```
<!-- /recipe:css -->

## Reduced motion

Nothing here moves, so there is nothing to disable. `prefers-contrast: more` removes the grain, because texture works against people who asked for clearer contrast.

## Mobile and touch

Works unchanged. The grain is a 200px tile repeated by the browser, so it does not scale with screen size. A fixed full-screen overlay is more expensive on low-end phones than on a laptop; if scrolling stutters, lower the opacity or remove it there.

## Performance

- The grain image is generated once by the browser and tiled. Do not apply `feTurbulence` as a live filter on a large moving element; that re-computes noise every frame.
- `filter: url(#...)` on an image is cheap for a few images and expensive for many large ones. Use it for hero and feature images, not for a thumbnail grid.
- The mesh is four gradients and no images, so it adds no requests.

## Pitfalls

- **Contrast checkers cannot see the grain.** It sits over everything, so a tool that reads colors from the page will report the contrast underneath it. Keep the opacity low (about 0.05 to 0.12) and verify by eye on the lightest and darkest areas.
- **`pointer-events: none` is required** on the grain. Without it, a full-screen overlay swallows every click. The test clicks a link beneath it.
- **Duotone depends on the source's brightness range.** A flat, low-contrast image maps to a narrow band of the two colors and looks muddy. Adjust the image first (or raise contrast in the matrix).
- **Keep decorative layers `aria-hidden`.** The grain, the filter definition, and the pattern carry no content.
- **Define the two duotone colors from the project's tokens.** The filter's `tableValues` are the channel values of the dark and light colors; recompute them when the palette changes.
