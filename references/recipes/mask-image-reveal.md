# Mask image reveal

An image is uncovered by a clip-path wipe while it settles from a slight zoom, when it scrolls into view. No library.

- **Demo:** [demos/mask-image-reveal.html](demos/mask-image-reveal.html)
- **Dependencies:** none
- **Verified:** Chromium, by `scripts/test_recipes.py` (default, reduced motion, no JavaScript). Not tested in Safari or Firefox.

## When to use

- Hero and editorial images where a single, considered arrival adds to the art direction.
- A handful of images per page. It reads as a signature when used sparingly.

## When not to use

- Every image on the page, or galleries and grids with many items.
- Images that are the page's primary content for the first screen on a slow connection: the reveal waits for scroll visibility and adds time before the image is fully seen.

## Code

Put this in `<head>` so the `js` class exists before first paint. Without JavaScript the image is simply shown.

<!-- recipe:head -->
```html
<script>document.documentElement.classList.add('js')</script>
```
<!-- /recipe:head -->

Markup (replace `assets/sample.svg` with your own image and keep real `alt`, `width`, and `height`):

<!-- recipe:html -->
```html
<figure class="reveal-mask">
  <img src="assets/sample.svg" alt="Abstract orange and navy gradient with a pale circle" width="1200" height="800">
</figure>
```
<!-- /recipe:html -->

Styles:

<!-- recipe:css -->
```css
.reveal-mask { margin: 0; overflow: hidden; }
.reveal-mask img { display: block; width: 100%; height: auto; }

/* Enhanced only when JavaScript runs, so the image is never hidden without it.
   The clip is on the <img>, not the <figure>: the observer must watch an element
   that is not itself clipped away (see Pitfalls). */
.js .reveal-mask img {
  clip-path: inset(0 0 100% 0);
  transform: scale(1.25);
  transition:
    clip-path var(--dur-scene, 1.2s) var(--ease-in-out, cubic-bezier(0.77, 0, 0.175, 1)),
    transform var(--dur-scene, 1.2s) var(--ease-out, cubic-bezier(0.16, 1, 0.3, 1));
}
.js .reveal-mask.is-visible img { clip-path: inset(0); transform: none; }

@media (prefers-reduced-motion: reduce) {
  .js .reveal-mask img { clip-path: none; transform: none; transition: none; }
}
```
<!-- /recipe:css -->

Script:

<!-- recipe:js -->
```js
const io = new IntersectionObserver((entries) => {
  entries.forEach((entry) => {
    if (!entry.isIntersecting) return;
    entry.target.classList.add('is-visible');
    io.unobserve(entry.target);
  });
}, { threshold: 0.25 });

document.querySelectorAll('.reveal-mask').forEach((el) => io.observe(el));
```
<!-- /recipe:js -->

## Reduced motion

The media query removes the clip and the zoom, so the image is fully visible from the start with no transition.

## Mobile and touch

Works unchanged. The wipe runs when the figure crosses 25% visibility, which is reliable on small screens; lower the threshold only for very tall images.

## Performance

`clip-path` and `transform` are cheap for a few elements but repaint-heavy across many. The 1.25x zoom means the browser rasterizes a larger image, so use correctly sized source files.

## Pitfalls

- **Observe the wrapper, not the clipped element.** `IntersectionObserver` treats a target that is fully clipped away as having no visible area, so it never fires. This recipe clips the `<img>` and observes the `<figure>`. The first version of this demo clipped the figure and the reveal never triggered; a test caught it.
- **Hide only under `.js`.** If the clip rule is on the base selector, the image is invisible when scripts fail.
- **Size the box.** Keep `width` and `height` on the image so the layout does not jump when it loads.
