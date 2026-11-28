# Pinned sequence

A section stays fixed in the viewport while its steps change as the visitor scrolls, then releases. Built with GSAP ScrollTrigger.

- **Demo:** [demos/pinned-sequence.html](demos/pinned-sequence.html)
- **Dependencies:** GSAP 3.12.5 and its ScrollTrigger plugin, loaded from cdnjs in the demo. Check GSAP's current license terms and self-host or bundle for production.
- **Verified:** Chromium, by `scripts/test_recipes.py` (pins, steps through, releases, stacked fallback on phone and reduced motion, un-pins on resize). Not tested in Safari or Firefox.

## When to use

- Explaining a process or product in 3 to 5 steps where seeing one idea at a time helps.
- Expressive and experimental projects with a signature moment of this kind.

## When not to use

- Content people need to scan or compare side by side: pinning hides everything except the current step.
- Long sequences. Each step costs the visitor a stretch of scrolling.
- Phones and reduced-motion users get a plain stacked section instead, so the content must read well that way too.

## Code

Markup:

<!-- recipe:html -->
```html
<section class="pin" data-pin>
  <div class="pin-stage">
    <article class="pin-step" data-step><h2>Research</h2><p>Understand the audience first.</p></article>
    <article class="pin-step" data-step><h2>Design</h2><p>Give it one clear idea.</p></article>
    <article class="pin-step" data-step><h2>Build</h2><p>Ship it fast and accessible.</p></article>
  </div>
</section>
```
<!-- /recipe:html -->

Styles:

<!-- recipe:css -->
```css
/* Default layout: the steps are an ordinary stacked section. This is what phones,
   reduced-motion users, and a page where GSAP failed to load all get. */
.pin-stage { display: grid; gap: 2rem; padding: 3rem 1.5rem; }
.pin-step h2 { margin: 0 0 0.5rem; font-size: clamp(2rem, 1rem + 4vw, 4rem); line-height: 1; }

/* Pinned layout: only applied by JavaScript, once the animation is actually running. */
.pin.is-pinned .pin-stage {
  min-height: 100vh; padding-block: 0;
  align-content: center; justify-items: start;
}
.pin.is-pinned .pin-step { grid-area: 1 / 1; }
```
<!-- /recipe:css -->

Script, after loading `gsap.min.js` and `ScrollTrigger.min.js`:

<!-- recipe:js -->
```js
gsap.registerPlugin(ScrollTrigger);

const section = document.querySelector('[data-pin]');
const steps = gsap.utils.toArray('[data-step]');
const mm = gsap.matchMedia();

// Pin only on wide screens for people who have not asked for less motion.
mm.add('(min-width: 768px) and (prefers-reduced-motion: no-preference)', () => {
  section.classList.add('is-pinned');
  // Animate `opacity`, not `autoAlpha`: autoAlpha also sets visibility:hidden, which would
  // remove the unseen steps from the accessibility tree. These steps have no controls in them.
  gsap.set(steps.slice(1), { opacity: 0, y: 40 });

  const timeline = gsap.timeline({
    defaults: { ease: 'none' },
    scrollTrigger: {
      trigger: section,
      start: 'top top',
      end: () => `+=${steps.length * 70}%`, // 70% of a viewport of scrolling per step
      pin: true,
      scrub: 0.6,
      anticipatePin: 1,
      invalidateOnRefresh: true,
    },
  });

  steps.forEach((step, i) => {
    if (i === 0) return;
    timeline
      .to(steps[i - 1], { opacity: 0, y: -40 }, i)
      .fromTo(step, { opacity: 0, y: 40 }, { opacity: 1, y: 0 }, i);
  });

  // Runs when the media query stops matching (resize, or the user changes a setting).
  return () => section.classList.remove('is-pinned');
});
```
<!-- /recipe:js -->

## Reduced motion

`gsap.matchMedia()` only runs the pinned animation when `prefers-reduced-motion: no-preference` matches. Otherwise the steps stay as an ordinary stacked section with every step visible. If the setting changes while the page is open, the cleanup function runs and the section un-pins.

## Mobile and touch

Below 768px the pin is not created. The stacked layout is the default styling, so there is no mobile-specific code to maintain. Pinning on phones fights the browser's address bar and momentum scrolling; do not enable it there without testing on devices.

## Performance

Animates `opacity` and `transform` only. Pinning adds a spacer element and scroll listeners, so keep to one or two pins per page and avoid nesting them. Call `ScrollTrigger.refresh()` after late-loading images change the page height.

## Pitfalls

- **The pinned layout is applied by JavaScript.** The `is-pinned` class, not a media query, switches on the overlapping grid. If GSAP fails to load (blocked CDN, offline), the steps remain a readable stacked section instead of an unreadable pile.
- **Keep the CSS and JS conditions in one place.** The matchMedia string in JavaScript is the only breakpoint; do not duplicate it in CSS.
- **`opacity`, not `autoAlpha`.** `autoAlpha` also sets `visibility: hidden`, which removes the unseen steps from the accessibility tree. Screen-reader users should be able to read every step. If a step contains links or buttons, hidden steps can still receive clicks and focus; give those steps a different treatment.
- **End distance:** `steps.length * 70%` is the scroll length. Increase it for a slower sequence; test with a trackpad and a mouse wheel.
- **Single-page apps:** call `mm.revert()` when the route changes so triggers do not leak.
