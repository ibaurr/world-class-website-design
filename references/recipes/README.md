# Recipes

Working implementations of common high-end interaction techniques. Each recipe has the same parts: when to use it, when not to, copy-ready code, the reduced-motion behavior, the mobile and touch behavior, performance notes, and the pitfalls found while testing it.

Use these during [creative direction](../creative-ambition.md) and implementation. Pick a recipe because it serves the project's big idea or signature moment, not because it is in this list. Adapt the timing, easing, and copy to the project's own motion tokens. Every recipe reads the custom properties defined in [`../templates/tokens.css`](../templates/tokens.css) (`--ease-out`, `--ease-in-out`, `--dur-ui`, `--dur-settle`, `--dur-reveal`, `--dur-scene`, `--stagger`) and falls back to a default when the project has not defined them.

## Index

| Recipe | What it does | Dependencies | Falls back to |
| --- | --- | --- | --- |
| [Split text reveal](split-text-reveal.md) | Headline words slide up out of a mask, staggered | None | Plain visible text |
| [Mask image reveal](mask-image-reveal.md) | Image wipes into view with a settling zoom | None | Image shown |
| [Magnetic button](magnetic-button.md) | A call to action drifts toward a nearby pointer | None | Normal link |
| [Marquee](marquee.md) | Seamless constant-speed ticker | None | Scrollable list |
| [Scroll-driven CSS](scroll-driven-css.md) | Progress bar and entrances tied to scroll, in CSS | None | Content in final state |
| [Pinned sequence](pinned-sequence.md) | Section pins while steps change | GSAP + ScrollTrigger | Stacked section |
| [View Transitions](view-transitions.md) | Shared element morphs between views | None | Plain swap |
| [Preloader and intro](preloader-intro.md) | Short first-visit counter and curtain | None | No intro |
| [Horizontal scroll](horizontal-scroll.md) | Vertical scroll moves a card row sideways | None | Native snap scroller |
| [Shader background](shader-background.md) | Animated WebGL gradient backdrop | None (WebGL) | CSS gradient |
| [Procedural texture](procedural-texture.md) | Film grain, duotone images, gradient mesh, dot pattern, with no image files | None | Plain surfaces |

## How these are kept honest

- Every recipe's code blocks are generated from a runnable page in [`demos/`](demos/), so what you read is what was tested. Run `python3 scripts/sync_recipes.py` to check them and `--write` to regenerate after editing a demo.
- `python3 -m unittest scripts.test_recipes` opens each demo in Chromium and checks its default behavior, reduced motion, phone or touch fallback, and failure paths (no JavaScript, no WebGL, blocked storage, missing API). It needs Playwright, and the pinned-sequence demo needs network access for GSAP.
- Verification is in Chromium only. Check Safari, Firefox, and real devices before shipping an effect that matters.

## Rules every recipe follows

1. The default state is the finished, readable state. Hiding or moving content happens only after JavaScript confirms the enhancement can run.
2. `prefers-reduced-motion: reduce` gets a usable alternative, usually the end state shown immediately.
3. Touch and small screens get a native or simpler experience rather than a shrunken desktop effect.
4. Only `transform` and `opacity` are animated where possible.
5. Decorative elements are `aria-hidden`; real text remains available to assistive technology.
6. Nothing traps scroll or keyboard focus.
