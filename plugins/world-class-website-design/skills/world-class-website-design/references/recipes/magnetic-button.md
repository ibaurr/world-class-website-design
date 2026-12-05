# Magnetic button

A call-to-action drifts slightly toward the pointer when the pointer is near it, then settles back. No library.

- **Demo:** [demos/magnetic-button.html](demos/magnetic-button.html)
- **Dependencies:** none
- **Verified:** Chromium, by `scripts/test_recipes.py` (pull and release, no runaway drift, reduced motion, touch). Not tested in Safari or Firefox.

## When to use

- One or two primary calls to action on an expressive or experimental page.
- A hover detail that makes an interface feel alive without changing layout.

## When not to use

- Dense rows of small links or navigation items: moving targets reduce click accuracy.
- Touch interfaces, where there is no hover. The recipe turns itself off there.
- Restrained, task-focused flows.

## Code

Markup:

<!-- recipe:html -->
```html
<a class="magnetic" href="#contact">Start a project</a>
```
<!-- /recipe:html -->

Styles:

<!-- recipe:css -->
```css
.magnetic {
  display: inline-block;
  padding: 1.1rem 2rem;
  border-radius: 999px;
  background: #ff4d00;
  color: #111;
  text-decoration: none;
  transition: transform var(--dur-settle, 0.6s) var(--ease-out, cubic-bezier(0.16, 1, 0.3, 1));
}
.magnetic:focus-visible { outline: 3px solid currentColor; outline-offset: 4px; }
```
<!-- /recipe:css -->

Script:

<!-- recipe:js -->
```js
const finePointer = matchMedia('(hover: hover) and (pointer: fine)');
const calm = matchMedia('(prefers-reduced-motion: reduce)');
const PULL = 0.25;   // how far the element follows the pointer (0 to 1)
const REACH = 60;    // px beyond the element's edge where the pull begins

const items = [...document.querySelectorAll('.magnetic')].map((el) => ({ el, x: 0, y: 0 }));
let pointer = null;
let queued = false;

function update() {
  queued = false;
  const enabled = pointer && finePointer.matches && !calm.matches;
  for (const item of items) {
    const rect = item.el.getBoundingClientRect();
    // Subtract the current offset so the element's own movement cannot feed back into the maths.
    const cx = rect.left + rect.width / 2 - item.x;
    const cy = rect.top + rect.height / 2 - item.y;
    const dx = enabled ? pointer.x - cx : 0;
    const dy = enabled ? pointer.y - cy : 0;
    const near = enabled && Math.hypot(dx, dy) < Math.max(rect.width, rect.height) / 2 + REACH;
    item.x = near ? dx * PULL : 0;
    item.y = near ? dy * PULL : 0;
    item.el.style.transform = near ? `translate(${item.x}px, ${item.y}px)` : '';
  }
}

function schedule() {
  if (!queued) { queued = true; requestAnimationFrame(update); }
}

addEventListener('pointermove', (e) => { pointer = { x: e.clientX, y: e.clientY }; schedule(); }, { passive: true });
document.addEventListener('pointerleave', () => { pointer = null; schedule(); });
```
<!-- /recipe:js -->

## Reduced motion

`calm.matches` is checked on every update, so the effect stops immediately if the setting changes, and the element returns to rest. The test confirms the button never moves with reduced motion on.

## Mobile and touch

The effect only runs for `(hover: hover) and (pointer: fine)`. On phones and tablets nothing is attached to the element's position, and it behaves as a normal link.

## Performance

Pointer events are coalesced into one update per animation frame, and the work is one rect read per button. For more than a few buttons, measure.

## Pitfalls

- **Feedback loop:** `getBoundingClientRect()` includes the current transform, so using it as the centre makes the button chase its own movement and drift further on every event. The code subtracts the current offset first. Keep that if you edit the maths.
- **Keep the pull small.** `PULL = 0.25` moves a target a quarter of the way to the pointer. Larger values make the button hard to click.
- **Focus ring:** the ring moves with the element, which is fine. Keep a visible `:focus-visible` style; the demo includes one.
- **Don't change the hit area.** Do not scale the button up on approach; it should stay at least as large as it started.
