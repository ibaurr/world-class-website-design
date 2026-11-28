# Scroll-driven CSS animation

A reading-progress bar and scroll-linked entrance animations written in CSS alone, with no scroll listener.

- **Demo:** [demos/scroll-driven-css.html](demos/scroll-driven-css.html)
- **Dependencies:** none
- **Verified:** Chromium, by `scripts/test_recipes.py` (progress at top and middle, entrance, reduced motion). Not tested in Safari or Firefox; check current browser support before relying on the effect.

## When to use

- Progress indicators and entrance effects tied to scroll position, where you want the smoothness and low cost of a native feature.
- As the first choice before reaching for a scroll library: it runs off the main thread where the browser supports it.

## When not to use

- When the effect is essential to understanding the content. It is a progressive enhancement, and some browsers will not run it.
- Complex multi-step choreography or pinning; use [pinned sequence](pinned-sequence.md).

## Code

Markup:

<!-- recipe:html -->
```html
<div class="sd-progress" aria-hidden="true"></div>
<section class="sd-reveal card"><h2>Arrives as you scroll</h2><p>No JavaScript is involved.</p></section>
```
<!-- /recipe:html -->

Styles:

<!-- recipe:css -->
```css
/* Base state is the finished state: unsupported browsers just see the content. */
.sd-progress {
  position: fixed; inset: 0 0 auto 0; height: 3px; z-index: 10;
  background: #ff4d00; transform: scaleX(0); transform-origin: 0 50%;
}

@supports (animation-timeline: view()) {
  @media (prefers-reduced-motion: no-preference) {
    /* Reading progress: tied to the page's scroll position. */
    .sd-progress { animation: sd-grow linear both; animation-timeline: scroll(root); }

    /* Entrance: tied to the element crossing into the viewport. */
    .sd-reveal {
      animation: sd-rise linear both;
      animation-timeline: view();
      animation-range: entry 0% entry 60%;
    }
  }
}

@keyframes sd-grow { from { transform: scaleX(0); } to { transform: scaleX(1); } }
@keyframes sd-rise {
  from { opacity: 0; transform: translateY(48px); }
  to   { opacity: 1; transform: none; }
}
```
<!-- /recipe:css -->

## Reduced motion

The animations are declared inside `@media (prefers-reduced-motion: no-preference)`, so with reduced motion on they are not applied. Content shows in its final state. The progress bar is decorative and is not drawn at all in that case; the test checks both.

## Mobile and touch

Works unchanged. Scroll-linked animation follows touch scrolling directly.

## Performance

Animate `transform` and `opacity` only. The browser can run these without JavaScript on the main thread, which is why this beats a scroll-listener implementation.

## Pitfalls

- **Base state is the finished state.** Unsupported browsers never run the animation, so the resting styles must already look right. The `@supports (animation-timeline: view())` gate keeps the "from" state from ever being applied there.
- **Decorative bars:** mark them `aria-hidden="true"`. They are not information.
- **`animation-range`:** `entry 0% entry 60%` finishes the entrance by the time 60% of the element has entered. Tune it so it completes before the element is centred.
- **Do not set a duration** to control speed; scroll distance does that.
- **Fixed headers:** a fixed progress bar sits above the header; check it does not cover focus rings.
