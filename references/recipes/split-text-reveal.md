# Split text reveal

Headline words slide up out of a mask, staggered, when the heading scrolls into view. No library.

- **Demo:** [demos/split-text-reveal.html](demos/split-text-reveal.html)
- **Dependencies:** none
- **Verified:** Chromium, by `scripts/test_recipes.py` (default, reduced motion, no JavaScript, accessible name). Not tested in Safari or Firefox.

## When to use

- Display headings and short statements, roughly one line to a few lines, where the arrival of the text is part of the first impression.
- Expressive and experimental projects with a type-led direction. Pair it with the project's motion tokens so every reveal shares one easing.

## When not to use

- Body copy or anything longer than a short statement: it is slow to read, expensive to split, and noisy.
- Text that changes often (live data, translations swapped at runtime) unless you re-run the split.
- Restrained projects, where text should simply be there.

## Code

Put this in `<head>` so the `js` class exists before first paint. Without JavaScript the heading is ordinary visible text.

<!-- recipe:head -->
```html
<script>document.documentElement.classList.add('js')</script>
```
<!-- /recipe:head -->

Markup:

<!-- recipe:html -->
```html
<h1 data-split>Make it unforgettable</h1>
```
<!-- /recipe:html -->

Styles:

<!-- recipe:css -->
```css
/* Visually hidden, but still read by assistive technology and found by search. */
.sr-only {
  position: absolute; width: 1px; height: 1px; margin: -1px; padding: 0;
  overflow: hidden; clip: rect(0 0 0 0); white-space: nowrap; border: 0;
}

/* Each word sits in a mask; the inner span slides up out of it. */
.js [data-split] .word {
  display: inline-block; overflow: hidden; vertical-align: top;
  padding-bottom: 0.12em; margin-bottom: -0.12em; /* keeps descenders from clipping */
}
.js [data-split] .word-inner {
  display: inline-block;
  transform: translateY(110%);
  transition: transform var(--dur-reveal, 0.9s) var(--ease-out, cubic-bezier(0.16, 1, 0.3, 1));
  transition-delay: calc(var(--i) * var(--stagger, 60ms));
}
.js [data-split].is-visible .word-inner { transform: none; }

@media (prefers-reduced-motion: reduce) {
  .js [data-split] .word-inner { transform: none; transition: none; }
}
```
<!-- /recipe:css -->

Script:

<!-- recipe:js -->
```js
document.querySelectorAll('[data-split]').forEach((el) => {
  const text = el.textContent.trim();
  const words = text.split(/\s+/);

  // Real text stays for screen readers; the animated copy is hidden from them.
  const real = document.createElement('span');
  real.className = 'sr-only';
  real.textContent = text;

  const visual = document.createElement('span');
  visual.setAttribute('aria-hidden', 'true');
  words.forEach((word, i) => {
    const outer = document.createElement('span');
    outer.className = 'word';
    const inner = document.createElement('span');
    inner.className = 'word-inner';
    inner.style.setProperty('--i', i);
    inner.textContent = word;
    outer.append(inner);
    visual.append(outer);
    if (i < words.length - 1) visual.append(' '); // a real space lets lines wrap
  });

  el.replaceChildren(real, visual);
});

const observer = new IntersectionObserver((entries) => {
  entries.forEach((entry) => {
    if (!entry.isIntersecting) return;
    entry.target.classList.add('is-visible');
    observer.unobserve(entry.target);
  });
}, { threshold: 0.4 });

document.querySelectorAll('[data-split]').forEach((el) => observer.observe(el));
```
<!-- /recipe:js -->

## Reduced motion

The media query removes the transform and the transition, so every word is in place immediately. The words are still wrapped, but nothing moves.

## Mobile and touch

Works unchanged. Stagger is per word, so a five-word heading adds about 0.3s of delay; keep the delay step small on narrow screens if the heading wraps to many lines.

## Performance

Animates `transform` only. The split runs once per heading, so keep it to headings. Splitting by word does not depend on font metrics, so it does not need to wait for fonts or re-run on resize (splitting by line does, and is not covered here).

## Pitfalls

- **Accessibility:** the visible words are `aria-hidden` and the real text sits in a visually hidden span. Do not put `aria-label` on a plain `p` or `span` instead; it is not reliably announced there.
- **Clipped descenders:** the mask uses `overflow: hidden`, which cuts off `g`, `y`, and `p` tails. The padding and negative margin on `.word` prevent it; keep them if you restyle.
- **Hiding without JavaScript:** every hiding rule is under `.js`. Do not move the initial transform to the base rule.
- **Stagger totals:** delay is `index * var(--stagger)` (60ms by default). A long heading can take a second to finish, which feels slow. Cap the delay or split fewer elements.
