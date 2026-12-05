# Horizontal scroll section

Vertical scrolling moves a row of cards sideways inside a pinned section. Falls back to a native snap scroller. No library.

- **Demo:** [demos/horizontal-scroll.html](demos/horizontal-scroll.html)
- **Dependencies:** none
- **Verified:** Chromium, by `scripts/test_recipes.py` (sideways travel, keyboard focus, phone and reduced-motion fallback, resize in both directions). Not tested in Safari or Firefox.

## When to use

- A short, ordered row (about 3 to 6 cards): a process, a timeline, a set of projects.
- Wide screens with a mouse or trackpad, where the direction change reads naturally.

## When not to use

- Content people want to compare or scan freely.
- Long rows: the visitor has to scroll a long way to leave the section.
- Touch devices. They get a native horizontal scroller instead, which is the better experience there.

## Code

Markup:

<!-- recipe:html -->
```html
<section class="hscroll" data-hscroll aria-label="Our process">
  <div class="hscroll-sticky">
    <ul class="hscroll-track">
      <li><h3>01 Listen</h3><p><a href="#s1">Read more</a></p></li>
      <li><h3>02 Explore</h3><p><a href="#s2">Read more</a></p></li>
      <li><h3>03 Shape</h3><p><a href="#s3">Read more</a></p></li>
      <li><h3>04 Build</h3><p><a href="#s4">Read more</a></p></li>
      <li><h3>05 Launch</h3><p><a href="#s5">Read more</a></p></li>
    </ul>
  </div>
</section>
```
<!-- /recipe:html -->

Styles:

<!-- recipe:css -->
```css
/* Default: a native horizontal scroller with snap points. This is what phones,
   touch devices, and reduced-motion users get, and it is fully usable on its own. */
.hscroll-track {
  display: flex; gap: 1rem; margin: 0; padding: 1.5rem; list-style: none;
  overflow-x: auto; scroll-snap-type: x mandatory;
}
.hscroll-track > li {
  flex: 0 0 min(80vw, 28rem); min-height: 16rem; padding: 1.5rem;
  scroll-snap-align: start; background: #111; color: #f4efe6;
}

/* Enhanced: JavaScript adds .is-pinned, makes the section tall, and moves the track. */
.hscroll.is-pinned .hscroll-sticky {
  position: sticky; top: 0; height: 100vh; overflow: hidden;
  display: flex; align-items: center;
}
.hscroll.is-pinned .hscroll-track {
  overflow: visible; scroll-snap-type: none; will-change: transform;
}
```
<!-- /recipe:css -->

Script:

<!-- recipe:js -->
```js
const section = document.querySelector('[data-hscroll]');
const sticky = section.querySelector('.hscroll-sticky');
const track = section.querySelector('.hscroll-track');
const wide = matchMedia('(min-width: 768px) and (hover: hover) and (prefers-reduced-motion: no-preference)');

let distance = 0;   // how far the track must travel sideways
let queued = false;

const clamp = (n) => Math.min(1, Math.max(0, n));

function measure() {
  distance = Math.max(0, track.scrollWidth - innerWidth);
  section.style.height = `${distance + innerHeight}px`; // vertical scroll length = sideways distance
}

function render() {
  queued = false;
  const travel = section.offsetHeight - innerHeight;
  const progress = travel > 0 ? clamp(-section.getBoundingClientRect().top / travel) : 0;
  track.style.transform = `translate3d(${-progress * distance}px, 0, 0)`;
}

function onScroll() {
  if (!queued) { queued = true; requestAnimationFrame(render); }
}

// Keyboard users tabbing to an off-screen card must be taken there: move the page scroll to match.
function onFocusIn(event) {
  const card = event.target.closest('li');
  sticky.scrollLeft = 0; // the browser may try to scroll the clipped box; undo it
  if (!card || distance === 0) return;
  const travel = section.offsetHeight - innerHeight;
  const wanted = clamp((card.offsetLeft - 24) / distance);
  scrollTo({ top: section.offsetTop + wanted * travel, behavior: 'instant' });
}

function onResize() { measure(); render(); }

function enable() {
  section.classList.add('is-pinned');
  measure(); render();
  addEventListener('scroll', onScroll, { passive: true });
  addEventListener('resize', onResize);
  track.addEventListener('focusin', onFocusIn);
}

function disable() {
  section.classList.remove('is-pinned');
  section.style.height = '';
  track.style.transform = '';
  removeEventListener('scroll', onScroll);
  removeEventListener('resize', onResize);
  track.removeEventListener('focusin', onFocusIn);
}

function sync() { wide.matches ? enable() : disable(); }
wide.addEventListener('change', sync);
sync();
```
<!-- /recipe:js -->

## Reduced motion

The enhancement requires `prefers-reduced-motion: no-preference`. Otherwise the section is a normal horizontal scroller with scroll snapping, controlled by the visitor.

## Mobile and touch

The enhancement requires a viewport of at least 768px and `(hover: hover)`. Phones and tablets keep the default `overflow-x: auto` scroller. The code listens for changes to the query, so resizing or rotating switches between the two modes and removes the inline height and transform.

## Performance

Scroll work is queued into one `requestAnimationFrame` per frame and only writes a `transform`. Use `will-change` only while pinned, as the demo does.

## Pitfalls

- **Keyboard focus.** Tabbing to an off-screen card must bring it into view. The focus handler moves the page scroll to match, and resets `scrollLeft` on the clipped box, which browsers otherwise change when focusing hidden content. Remove it and the test fails because the focused card stays off screen.
- **`position: sticky` and ancestors.** An ancestor with `overflow: hidden` (often `body`) stops sticky from working. Use `overflow: clip` on ancestors instead.
- **Height maths.** The section's height is the sideways distance plus one viewport, so scrolling one pixel moves the track one pixel. Re-measure after images and fonts load.
- **No trapping.** The section ends; the page continues. Check there is always a way past it with the keyboard.
- **Do not hijack wheel events.** This recipe maps ordinary scroll position to movement and never prevents default scrolling.
