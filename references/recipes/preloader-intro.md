# Preloader and intro

A brief counter and curtain on the first visit of a session, capped in length, never shown with reduced motion or without JavaScript.

- **Demo:** [demos/preloader-intro.html](demos/preloader-intro.html)
- **Dependencies:** none
- **Verified:** Chromium, by `scripts/test_recipes.py` (plays once then ends, not repeated on reload, reduced motion, no JavaScript, blocked storage). Not tested in Safari or Firefox.

## When to use

- Brand-led sites where an opening moment is part of the identity, and the content is heavy enough that a short intro hides loading.

## When not to use

- Most sites. A preloader adds time before people see the page. If the page loads quickly, skip it.
- Task-led or content-led pages, and any return-visit-heavy product.
- Never use it to hide a slow site; fix the weight instead.

## Code

Put this in `<head>`. It runs before first paint and decides whether the intro plays.

<!-- recipe:head -->
```html
<script>
  // Runs before first paint. The intro plays once per tab session, never with
  // reduced motion, and never if storage is unavailable.
  (function () {
    var root = document.documentElement;
    root.classList.add('js');
    try {
      var calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
      if (!calm && !sessionStorage.getItem('intro-seen')) root.classList.add('intro');
    } catch (e) {}
  })();
</script>
```
<!-- /recipe:head -->

Markup, as the first element in `<body>`:

<!-- recipe:html -->
```html
<div class="curtain" aria-hidden="true"><span class="curtain-count">0</span></div>
```
<!-- /recipe:html -->

Styles:

<!-- recipe:css -->
```css
/* The curtain exists only while the intro class is on <html>, so no-JS and
   reduced-motion visitors never see it. */
.curtain {
  display: none;
  position: fixed; inset: 0; z-index: 100;
  place-items: center;
  background: var(--ink); color: var(--paper);
  font: 700 clamp(3rem, 2rem + 8vw, 8rem)/1 Georgia, serif;
  font-variant-numeric: tabular-nums;
}
.intro .curtain { display: grid; }
.curtain.is-leaving {
  transform: translateY(-100%);
  transition: transform var(--dur-reveal, 0.9s) var(--ease-in-out, cubic-bezier(0.77, 0, 0.175, 1));
}
```
<!-- /recipe:css -->

Script:

<!-- recipe:js -->
```js
const root = document.documentElement;
const curtain = document.querySelector('.curtain');
const counter = document.querySelector('.curtain-count');

if (root.classList.contains('intro') && curtain) {
  const MIN = 900;   // ms: shortest the intro may take
  const MAX = 2500;  // ms: the intro never blocks longer than this, loaded or not
  const start = performance.now();
  let loaded = document.readyState === 'complete';
  addEventListener('load', () => { loaded = true; });

  const finish = () => {
    root.classList.remove('intro');
    try { sessionStorage.setItem('intro-seen', '1'); } catch (e) {}
  };

  const tick = (now) => {
    const elapsed = now - start;
    const progress = Math.min(elapsed / MIN, 1);
    counter.textContent = Math.round(progress * 100);

    if ((progress === 1 && loaded) || elapsed > MAX) {
      curtain.classList.add('is-leaving');
      curtain.addEventListener('transitionend', finish, { once: true });
      setTimeout(finish, 1400); // safety net if the transition never reports back
    } else {
      requestAnimationFrame(tick);
    }
  };
  requestAnimationFrame(tick);
}
```
<!-- /recipe:js -->

## Reduced motion

The head script does not add the `intro` class when reduced motion is on, so the curtain never displays. The page appears immediately.

## Mobile and touch

Works unchanged. Keep the total short; the minimum is 900ms and the maximum is 2.5s.

## Performance

The intro never waits longer than `MAX`, whether or not the `load` event has fired. The counter is driven by `requestAnimationFrame`; the curtain exit is a single `transform` transition. Measure LCP and interaction latency with the intro enabled, because it is time added to the first visit.

## Pitfalls

- **No JavaScript, no curtain.** The curtain is `display: none` unless the `intro` class is on `<html>`, and only JavaScript adds it. Do not make the curtain visible by default.
- **Once per session.** `sessionStorage` is read inside `try`/`catch`. If storage is blocked, the intro is skipped rather than breaking the page; the test blocks it to prove this.
- **Content beneath the curtain is still focusable.** For intros longer than a second, set `inert` on `<main>` while the curtain is up, and remove it in `finish`.
- **Safety nets:** `finish` is also called by a timeout, in case `transitionend` never fires, and it is safe to call twice.
- **Do not fake progress.** The counter is a design element, not a loading indicator. Never present it as real download progress.
