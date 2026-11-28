# Marquee

A seamless, constant-speed horizontal ticker for logos or a short phrase. CSS only.

- **Demo:** [demos/marquee.html](demos/marquee.html)
- **Dependencies:** none
- **Verified:** Chromium, by `scripts/test_recipes.py` (running, pause on hover, hidden duplicate, reduced motion). Not tested in Safari or Firefox.

## When to use

- A client or press logo strip, or a repeated brand phrase, where continuous movement is part of the character.
- Short lists that fit inside one track and are not essential reading.

## When not to use

- Content people must read or act on: moving text is hard to read and moving links are hard to click.
- Long lists or paragraphs.
- Pages that already carry other continuous motion.

## Code

Markup:

<!-- recipe:html -->
```html
<div class="marquee">
  <ul class="marquee-track">
    <li>Northwind</li><li>Halcyon</li><li>Parallel</li><li>Orbit &amp; Co</li><li>Fieldwork</li>
  </ul>
  <!-- Duplicate for the seamless loop; hidden from assistive technology. -->
  <ul class="marquee-track" aria-hidden="true">
    <li>Northwind</li><li>Halcyon</li><li>Parallel</li><li>Orbit &amp; Co</li><li>Fieldwork</li>
  </ul>
</div>
```
<!-- /recipe:html -->

Styles:

<!-- recipe:css -->
```css
.marquee {
  --gap: 3rem;
  display: flex;
  gap: var(--gap);
  overflow: hidden;
  user-select: none;
}
.marquee-track {
  display: flex;
  flex: none;
  gap: var(--gap);
  min-width: 100%;
  justify-content: space-around;
  margin: 0;
  padding: 0;
  list-style: none;
  animation: marquee var(--marquee-time, 30s) linear infinite; /* constant speed: linear is correct here */
}
@keyframes marquee {
  to { transform: translateX(calc(-100% - var(--gap))); }
}

/* Let people stop it to read: pause on hover and when anything inside has focus. */
.marquee:hover .marquee-track,
.marquee:focus-within .marquee-track { animation-play-state: paused; }

@media (prefers-reduced-motion: reduce) {
  .marquee { overflow-x: auto; }              /* still reachable, by scrolling */
  .marquee-track { animation: none; }
  .marquee-track[aria-hidden="true"] { display: none; } /* drop the duplicate */
}
```
<!-- /recipe:css -->

## Reduced motion

The animation is removed, the duplicate track is hidden, and the strip becomes a horizontally scrollable list, so every item is still reachable. The test checks all three.

## Mobile and touch

Works unchanged. Hover does not exist on touch, so the pause-on-hover rule gives touch users no control. If the strip runs next to other content for more than a few seconds, add a visible pause button (WCAG 2.2.2, Pause, Stop, Hide).

## Performance

One `transform` animation per track, so it can run on the compositor. Avoid putting heavy images or filters inside the track.

## Pitfalls

- **Seamless loop:** the second track must be an exact copy, and the keyframe distance is the track width plus the gap. If the track is narrower than the container, add items until it is wider.
- **Duplicate content:** the copy is `aria-hidden="true"` so assistive technology reads the list once. Do not make the copy focusable.
- **Easing:** `linear` is correct here. Any easing makes the loop visibly pulse at the seam.
- **Speed:** control it with `--marquee-time`. Keep it slow enough to read the items at a glance.
