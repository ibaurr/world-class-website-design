# View Transitions

A shared image morphs between a grid and a detail view using the View Transitions API, with a plain swap as the fallback.

- **Demo:** [demos/view-transitions.html](demos/view-transitions.html)
- **Dependencies:** none
- **Verified:** Chromium, by `scripts/test_recipes.py` (transitions run, focus handling, reduced motion, browsers without the API). Not tested in Safari or Firefox; support for same-document and cross-document transitions differs, so check current support.

## When to use

- A state change where an element keeps its identity: grid to detail, tab to tab, a card expanding.
- Page-to-page navigation in a multi-page site, where it replaces a heavy client-side router just to animate.

## When not to use

- Large DOM swaps where the browser must capture a lot of content: the capture is not free.
- When the change needs to be instant for task flows.

## Code

Markup:

<!-- recipe:html -->
```html
<div class="grid" id="grid">
  <button class="card" type="button" data-title="Project one">
    <img src="assets/sample.svg" alt="" width="1200" height="800">
    <span>Project one</span>
  </button>
  <button class="card" type="button" data-title="Project two">
    <img src="assets/sample.svg" alt="" width="1200" height="800">
    <span>Project two</span>
  </button>
</div>

<article class="detail" id="detail" hidden>
  <button type="button" id="back">Back to projects</button>
  <img src="assets/sample.svg" alt="" width="1200" height="800">
  <h1 id="detail-title"></h1>
</article>
```
<!-- /recipe:html -->

Styles:

<!-- recipe:css -->
```css
[hidden] { display: none !important; }

/* The shared image morphs between its two positions. */
::view-transition-group(hero) {
  animation-duration: var(--dur-settle, 0.6s);
  animation-timing-function: var(--ease-out, cubic-bezier(0.16, 1, 0.3, 1));
}
/* Everything else crossfades quickly. */
::view-transition-old(root),
::view-transition-new(root) { animation-duration: var(--dur-ui, 0.3s); }

@media (prefers-reduced-motion: reduce) {
  ::view-transition-group(*),
  ::view-transition-old(*),
  ::view-transition-new(*) { animation: none !important; }
}
```
<!-- /recipe:css -->

Script:

<!-- recipe:js -->
```js
const grid = document.getElementById('grid');
const detail = document.getElementById('detail');
const detailImg = detail.querySelector('img');
const detailTitle = document.getElementById('detail-title');
const back = document.getElementById('back');

// Run `update` inside a view transition when the browser supports it and the
// user has not asked for reduced motion; otherwise just run it.
// Always returns a promise that settles when any animation has finished.
function transition(update) {
  const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
  if (!document.startViewTransition || calm) { update(); return Promise.resolve(); }
  return document.startViewTransition(update).finished;
}

let opened = null;

grid.addEventListener('click', (event) => {
  const card = event.target.closest('.card');
  if (!card) return;
  opened = card;
  const img = card.querySelector('img');
  img.style.viewTransitionName = 'hero'; // the old state captures this element...
  transition(() => {
    img.style.viewTransitionName = '';
    detailTitle.textContent = card.dataset.title;
    grid.hidden = true;
    detail.hidden = false;
    detailImg.style.viewTransitionName = 'hero'; // ...and the new state captures this one
    back.focus();
  });
});

back.addEventListener('click', () => {
  const img = opened.querySelector('img');
  transition(() => {
    detailImg.style.viewTransitionName = '';
    detail.hidden = true;
    grid.hidden = false;
    img.style.viewTransitionName = 'hero';
    opened.focus();
  }).then(() => { img.style.viewTransitionName = ''; }); // names must be unique, so clear it afterwards
});
```
<!-- /recipe:js -->

For navigation between separate pages on the same origin, no JavaScript is needed. Opt in with CSS on both pages and give shared elements matching `view-transition-name` values:

```css
@view-transition { navigation: auto; }
```

## Reduced motion

The script skips `startViewTransition` entirely when reduced motion is on and just runs the update; the CSS also sets the transition animations to `none` as a second line of defence. The test confirms no transition starts.

## Mobile and touch

Works unchanged. Keep durations short on touch; a long morph feels like lag.

## Performance

The browser snapshots the old and new states, so keep the animated area simple. The root crossfade is set to 0.3s because the page is not interactive while it runs.

## Pitfalls

- **Names must be unique at any moment.** Two elements with the same `view-transition-name` cancel the transition. The code sets the name on the clicked card just before the transition, moves it to the detail image inside the update callback, and clears it afterwards using the transition's `finished` promise.
- **Feature-detect.** `document.startViewTransition` is missing in some browsers; the wrapper falls back to a plain update, and the test deletes the API to prove it.
- **Move focus yourself.** The demo focuses the Back button on open and the card on return. A view transition does not manage focus for you.
- **`hidden` needs a rule.** A `display` declaration on an element will override the `hidden` attribute, which the demo guards against with `[hidden] { display: none !important; }`.
