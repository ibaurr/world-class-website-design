# Composition

Use this when planning how sections are arranged, after the [divergence step](divergence.md) and before building. It exists because of one observation: two independent builds of the same brief produced the same page below the hero (hero, work, studio, contact, footer), and judges called both "a conventional layout". Section composition is where a page either has a point of view or turns into a template.

Each pattern is a small, working HTML and CSS skeleton. It uses the custom properties from [`tokens.css`](templates/tokens.css), starts mobile-first, and is browser-tested at 320, 768, and 1440 px for sideways overflow and errors. Treat a skeleton as a starting structure to restyle, not a finished design. The sample text is placeholder; replace every word with the project's real content, and never invent facts to fill a pattern.

## Rules for the whole page

1. **No two neighbouring sections share a pattern.** A page of one repeated pattern reads as a template however good the pattern is.
2. **Use at least three different section patterns** on any page with four or more sections, and make the hero a different pattern from the section that follows it.
3. **Vary scale and density on purpose.** Follow a dense section with a sparse one, and a wide one with a narrow one. Rhythm comes from contrast.
4. **Match the pattern to the content, not the other way round.** A list of projects wants a pattern built for lists. Do not make three features into a card grid just because card grids are what comes to mind.
5. **Use the split sticky at most once on a page, and only for content it suits.** It is the pattern builds with this skill fall back on. In the [Plan A batch](https://github.com/ibaurr/world-class-website-design/blob/main/evals/pilots/plan-a/README.md) it appeared in 7 of 9 with-skill pages and in none of the baseline pages, including for opening hours and forms. In [Plan B](https://github.com/ibaurr/world-class-website-design/blob/main/evals/pilots/plan-b/README.md), with the pattern dealt far less often and this rule written down, it was still on 6 of 9 pages, and one used it for four sections in a row. A dealt option that every build takes is a new default, not a way out of the old one.
6. **Know the default so you can leave it on purpose.** The default page is: centered hero with a gradient, three feature cards, alternating image and text rows, a logo strip, a testimonial, a closing call to action. Use any piece of it only when the content calls for it.

`<skill>/scripts/check_site.py` checks rules 1 and 5 on the rendered page and warns, naming the sections by heading, when neighbouring sections share a layout or more than one section is a sticky split. Treat those warnings like failures: change the composition, or merge the sections if they are really one.

## Choosing by content

| The content is | Patterns to consider |
| --- | --- |
| A list of projects, products, or documents | [Index list](#index-list-index-list), [Specimen grid](#specimen-grid-specimen-grid), [Offset gallery](#offset-gallery-offset-gallery) |
| A story or explanation | [Long read](#long-read-long-read), [Split sticky](#split-sticky-split-sticky), [Marginalia](#marginalia-marginalia), [Two voice](#two-voice-two-voice) |
| Steps, a process, or a history | [Timeline rail](#timeline-rail-timeline-rail), [Disclosure list](#disclosure-list-disclosure-list), [Split sticky](#split-sticky-split-sticky), [Index list](#index-list-index-list) |
| Real figures the brief supplies | [Big numbers](#big-numbers-big-numbers), [Ruled columns](#ruled-columns-ruled-columns), [Spec table](#spec-table-spec-table) |
| Several parallel points | [Ruled columns](#ruled-columns-ruled-columns), [Spec table](#spec-table-spec-table), [Disclosure list](#disclosure-list-disclosure-list) |
| A pause, a claim, or a call to action | [Band](#band-band), [Pull statement](#pull-statement-pull-statement) |
| A contact or booking form | [Sentence form](#sentence-form-sentence-form), [Ruled form](#ruled-form-ruled-form) |
| The end of the page | [Finale footer](#finale-footer-finale-footer), [Quiet footer](#quiet-footer-quiet-footer) |

## Hero patterns

### Type hero (`type-hero`)

The headline is the hero. Everything else is small.

**Use when:** the concept is typographic, the brand has a strong line, or there is no honest imagery to lead with.
**Avoid when:** the headline is long or generic. Type at this scale exposes weak copy.

```html
<section class="type-hero" aria-labelledby="th-title">
  <p class="type-hero__kicker">Category or place</p>
  <h1 id="th-title" class="type-hero__title">One line that carries the site</h1>
  <p class="type-hero__lede">A single supporting sentence.</p>
  <a class="type-hero__cta" href="#next">Primary action</a>
</section>
```

```css
.type-hero { min-height: min(100svh, 56rem); display: grid; align-content: end; gap: var(--space-m);
  padding: var(--space-2xl) var(--gutter) var(--space-xl); }
.type-hero__kicker { margin: 0; font: 500 var(--step--1)/1 var(--font-text); letter-spacing: var(--tracking-label); text-transform: uppercase; }
.type-hero__title { margin: 0; max-width: 14ch; font: 400 var(--step-display)/var(--leading-tight) var(--font-display);
  letter-spacing: var(--tracking-display); text-wrap: balance; }
.type-hero__lede { margin: 0; max-width: var(--measure); font-size: var(--step-1); }
.type-hero__cta { justify-self: start; color: var(--color-ink); text-underline-offset: .2em; }
```

**Mobile:** one column, headline stays the largest element; the token scale shrinks it. Keep headline words short enough to fit 320 px without breaking mid-word.
**Accessibility:** one `h1`. The kicker is a paragraph, not a heading.

### Split hero (`split-hero`)

Text on one side, one strong object on the other.

**Use when:** there is a diagram, an illustration, or a real product image that explains the offer.
**Avoid when:** the object is decoration. A stock-looking picture beside a headline is the most common template hero.

```html
<section class="split-hero" aria-labelledby="sh-title">
  <div class="split-hero__text">
    <h1 id="sh-title">What this is, plainly</h1>
    <p>One honest sentence about who it is for.</p>
    <a href="#next">Primary action</a>
  </div>
  <figure class="split-hero__object" role="img" aria-label="Diagram of how the parts connect">
    <svg viewBox="0 0 120 120" aria-hidden="true">
      <circle cx="40" cy="60" r="28" fill="none" stroke="currentColor" stroke-width="2"/>
      <circle cx="80" cy="60" r="28" fill="none" stroke="currentColor" stroke-width="2"/>
    </svg>
  </figure>
</section>
```

```css
.split-hero { display: grid; gap: var(--space-xl); align-items: center; padding: var(--space-xl) var(--gutter); }
.split-hero h1 { margin: 0 0 var(--space-s); font: 400 var(--step-4)/var(--leading-tight) var(--font-display); text-wrap: balance; }
.split-hero p { max-width: var(--measure); }
.split-hero a { color: var(--color-ink); text-underline-offset: .2em; }
.split-hero__object { margin: 0; color: var(--color-accent); }
.split-hero__object svg { display: block; width: 100%; height: auto; max-width: 28rem; margin-inline: auto; }
@media (min-width: 48em) { .split-hero { grid-template-columns: minmax(0, 7fr) minmax(0, 5fr); } }
```

**Mobile:** stacks, text first. The object follows and may be shortened.
**Accessibility:** the figure carries the description once; the SVG inside is hidden from assistive technology.

### Index hero (`index-hero`)

The list of work is the hero. The visitor sees the content immediately.

**Use when:** the work speaks for itself: studios, archives, catalogues, tool directories.
**Avoid when:** the visitor needs the offer explained before the list means anything.

```html
<section class="index-hero" aria-labelledby="ih-title">
  <h1 id="ih-title" class="index-hero__title">Studio name</h1>
  <ol class="index-hero__list">
    <li><a href="#a"><span class="num">01</span><span class="name">First project</span><span class="meta">Identity, 2024</span></a></li>
    <li><a href="#b"><span class="num">02</span><span class="name">Second project</span><span class="meta">Website, 2024</span></a></li>
    <li><a href="#c"><span class="num">03</span><span class="name">Third project</span><span class="meta">Editorial, 2023</span></a></li>
  </ol>
</section>
```

```css
.index-hero { padding: var(--space-xl) var(--gutter); }
.index-hero__title { margin: 0 0 var(--space-l); font: 500 var(--step--1)/1 var(--font-text); letter-spacing: var(--tracking-label); text-transform: uppercase; }
.index-hero__list { margin: 0; padding: 0; list-style: none; border-top: 1px solid var(--color-line-strong); }
.index-hero__list a { display: grid; grid-template-columns: 2.5rem minmax(0, 1fr); gap: 0 var(--space-s); align-items: baseline;
  padding: var(--space-m) 0; border-bottom: 1px solid var(--color-line); color: inherit; text-decoration: none; }
.index-hero__list .name { font: 400 var(--step-3)/var(--leading-tight) var(--font-display); }
.index-hero__list .meta { grid-column: 2; font-size: var(--step--1); color: var(--color-ink-muted); }
.index-hero__list a:hover .name, .index-hero__list a:focus-visible .name { text-decoration: underline; text-underline-offset: .15em; }
@media (min-width: 48em) {
  .index-hero__list a { grid-template-columns: 3rem minmax(0, 1fr) auto; }
  .index-hero__list .meta { grid-column: 3; }
}
```

**Mobile:** each row keeps number and name, with the meta line beneath.
**Accessibility:** it is a real ordered list of real links; hover is an underline, not a layout change.

### Statement hero (`statement-hero`)

One sentence, a lot of space, one action.

**Use when:** the position is strong enough to stand alone: a studio, a manifesto, a campaign.
**Avoid when:** the visitor needs to see what you sell within the first screen.

```html
<section class="statement-hero" aria-labelledby="st-title">
  <h1 id="st-title" class="statement-hero__text">We make quiet things <em>that are hard to forget.</em></h1>
  <a class="statement-hero__cta" href="#next">See the work</a>
</section>
```

```css
.statement-hero { min-height: min(90svh, 52rem); display: grid; align-content: center; justify-items: start; gap: var(--space-xl);
  padding: var(--space-2xl) var(--gutter); }
.statement-hero__text { margin: 0; max-width: 18ch; font: 400 var(--step-5)/var(--leading-tight) var(--font-display);
  letter-spacing: var(--tracking-display); text-wrap: balance; }
.statement-hero__text em { font-style: italic; color: var(--color-accent); }
.statement-hero__cta { color: var(--color-ink); text-underline-offset: .2em; }
```

**Mobile:** same layout, smaller type by the token scale.
**Accessibility:** the accent color on large text still needs contrast; check it against the background.

### Stage hero (`stage-hero`)

A single object on an open field, with small type in the corners.

**Use when:** there is one thing worth looking at: a product diagram, a generated graphic, a [shader background](recipes/shader-background.md).
**Avoid when:** the object needs a paragraph to make sense.

```html
<section class="stage-hero" aria-labelledby="sg-title">
  <h1 id="sg-title" class="stage-hero__title">Name</h1>
  <p class="stage-hero__corner stage-hero__corner--tr">Place or year</p>
  <div class="stage-hero__object" role="img" aria-label="Concentric rings, one slightly off-centre">
    <svg viewBox="0 0 200 200" aria-hidden="true">
      <circle cx="100" cy="100" r="80" fill="none" stroke="currentColor"/>
      <circle cx="108" cy="100" r="50" fill="none" stroke="currentColor"/>
      <circle cx="116" cy="100" r="20" fill="currentColor"/>
    </svg>
  </div>
  <p class="stage-hero__corner stage-hero__corner--bl">Scroll</p>
</section>
```

```css
.stage-hero { position: relative; min-height: min(100svh, 52rem); display: grid; place-items: center; padding: var(--space-xl) var(--gutter); }
.stage-hero__title { position: absolute; top: var(--space-m); left: var(--gutter); margin: 0; font: 500 var(--step--1)/1 var(--font-text);
  letter-spacing: var(--tracking-label); text-transform: uppercase; }
.stage-hero__corner { position: absolute; margin: 0; font-size: var(--step--1); color: var(--color-ink-muted); }
.stage-hero__corner--tr { top: var(--space-m); right: var(--gutter); }
.stage-hero__corner--bl { bottom: var(--space-m); left: var(--gutter); }
.stage-hero__object { width: min(70vw, 28rem); color: var(--color-accent); }
.stage-hero__object svg { display: block; width: 100%; height: auto; }
```

**Mobile:** the object scales with the viewport; corner text stays small and out of its way.
**Accessibility:** the object has one description; corner text is plain text, not the only way to reach anything.

## Section patterns

### Index list (`index-list`)

Rows with a title, a short line, and a year or tag, like a table of contents.

**Use when:** four or more items of the same kind: projects, services, documents, releases.
**Avoid when:** each item needs an image to be understood.

```html
<section class="index-list" aria-labelledby="il-title">
  <h2 id="il-title">Selected work</h2>
  <ul>
    <li><a href="#a"><span class="t">First item</span><span class="d">One plain line about it.</span><span class="y">2024</span></a></li>
    <li><a href="#b"><span class="t">Second item</span><span class="d">One plain line about it.</span><span class="y">2023</span></a></li>
    <li><a href="#c"><span class="t">Third item</span><span class="d">One plain line about it.</span><span class="y">2022</span></a></li>
  </ul>
</section>
```

```css
.index-list { padding: var(--space-2xl) var(--gutter); }
.index-list h2 { margin: 0 0 var(--space-l); font: 400 var(--step-3)/var(--leading-tight) var(--font-display); }
.index-list ul { margin: 0; padding: 0; list-style: none; }
.index-list a { display: grid; gap: var(--space-3xs) var(--space-m); padding: var(--space-m) 0; border-top: 1px solid var(--color-line);
  color: inherit; text-decoration: none; }
.index-list li:last-child a { border-bottom: 1px solid var(--color-line); }
.index-list .t { font: 500 var(--step-1)/var(--leading-heading) var(--font-text); }
.index-list .d, .index-list .y { color: var(--color-ink-muted); font-size: var(--step--1); }
.index-list a:hover .t, .index-list a:focus-visible .t { text-decoration: underline; text-underline-offset: .15em; }
@media (min-width: 48em) {
  .index-list a { grid-template-columns: minmax(0, 2fr) minmax(0, 3fr) auto; align-items: baseline; }
}
```

**Mobile:** each row stacks to title, line, year.
**Accessibility:** real list, real links. Do not rely on color alone to show the hover state.

### Split sticky (`split-sticky`)

A heading and short intro stay in view while longer content scrolls beside them.

**Use when:** an explanation has a spine: steps, services, a three-part argument.
**Avoid when:** the content is short, the sticky side would be taller than the viewport, or the page already has one. For a set of named items with short definitions, a [spec table](#spec-table-spec-table) says the same thing without the sticky column.

```html
<section class="split-sticky" aria-labelledby="ss-title">
  <div class="split-sticky__head">
    <h2 id="ss-title">What we do</h2>
    <p>A short framing sentence that stays beside the content.</p>
  </div>
  <div class="split-sticky__body">
    <article><h3>First part</h3><p>Plain explanation of the first part, in a sentence or two.</p></article>
    <article><h3>Second part</h3><p>Plain explanation of the second part, in a sentence or two.</p></article>
    <article><h3>Third part</h3><p>Plain explanation of the third part, in a sentence or two.</p></article>
  </div>
</section>
```

```css
.split-sticky { display: grid; gap: var(--space-xl); padding: var(--space-2xl) var(--gutter); }
.split-sticky h2 { margin: 0 0 var(--space-s); font: 400 var(--step-3)/var(--leading-tight) var(--font-display); }
.split-sticky__body { display: grid; gap: var(--space-xl); }
.split-sticky article { padding-top: var(--space-m); border-top: 1px solid var(--color-line); }
.split-sticky h3 { margin: 0 0 var(--space-2xs); font: 500 var(--step-1)/var(--leading-heading) var(--font-text); }
@media (min-width: 56em) {
  .split-sticky { grid-template-columns: minmax(0, 4fr) minmax(0, 6fr); gap: var(--space-2xl); }
  .split-sticky__head { position: sticky; top: var(--space-l); align-self: start; }
  .split-sticky__body { gap: var(--space-2xl); }
}
```

**Mobile:** no sticky; the heading simply comes first.
**Accessibility:** sticky is positioning only, so reading and focus order are unchanged. Check that the sticky block never covers the focused control.

### Offset gallery (`offset-gallery`)

Items of different sizes on a loose grid, some shifted down, with deliberate asymmetry.

**Use when:** there are real images or real visual artefacts with different proportions.
**Avoid when:** there are fewer than four items, or no honest imagery. Empty boxes read as unfinished.

```html
<section class="offset-gallery" aria-labelledby="og-title">
  <h2 id="og-title">Gallery</h2>
  <div class="offset-gallery__grid">
    <figure class="a"><div class="ph" role="img" aria-label="First artefact"></div><figcaption>First, 2024</figcaption></figure>
    <figure class="b"><div class="ph" role="img" aria-label="Second artefact"></div><figcaption>Second, 2024</figcaption></figure>
    <figure class="c"><div class="ph" role="img" aria-label="Third artefact"></div><figcaption>Third, 2023</figcaption></figure>
    <figure class="d"><div class="ph" role="img" aria-label="Fourth artefact"></div><figcaption>Fourth, 2023</figcaption></figure>
  </div>
</section>
```

```css
.offset-gallery { padding: var(--space-2xl) var(--gutter); }
.offset-gallery h2 { margin: 0 0 var(--space-l); font: 400 var(--step-3)/var(--leading-tight) var(--font-display); }
.offset-gallery__grid { display: grid; gap: var(--space-l); }
.offset-gallery figure { margin: 0; }
.offset-gallery .ph { aspect-ratio: 4 / 3; background: var(--color-surface); border: 1px solid var(--color-line); }
.offset-gallery .b .ph { aspect-ratio: 3 / 4; }
.offset-gallery .d .ph { aspect-ratio: 1; }
.offset-gallery figcaption { margin-top: var(--space-2xs); font-size: var(--step--1); color: var(--color-ink-muted); }
@media (min-width: 48em) {
  .offset-gallery__grid { grid-template-columns: repeat(12, minmax(0, 1fr)); align-items: start; }
  .offset-gallery .a { grid-column: 1 / span 7; }
  .offset-gallery .b { grid-column: 9 / span 4; margin-top: var(--space-2xl); }
  .offset-gallery .c { grid-column: 2 / span 4; margin-top: calc(var(--space-xl) * -1); }
  .offset-gallery .d { grid-column: 7 / span 5; }
}
```

**Mobile:** a single column in source order, with the offsets removed.
**Accessibility:** every real image needs real alt text, not the placeholder labels above. Keep captions as text.

### Ruled columns (`ruled-columns`)

Parallel points separated by hairlines. No cards, no icons.

**Use when:** two to four equal points: principles, services, differences.
**Avoid when:** the points are not really parallel, or there are more than four.

```html
<section class="ruled-columns" aria-labelledby="rc-title">
  <h2 id="rc-title">How we work</h2>
  <div class="ruled-columns__grid">
    <div><h3>First</h3><p>One or two plain sentences.</p></div>
    <div><h3>Second</h3><p>One or two plain sentences.</p></div>
    <div><h3>Third</h3><p>One or two plain sentences.</p></div>
  </div>
</section>
```

```css
.ruled-columns { padding: var(--space-2xl) var(--gutter); }
.ruled-columns h2 { margin: 0 0 var(--space-l); font: 400 var(--step-3)/var(--leading-tight) var(--font-display); }
.ruled-columns__grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(min(100%, 14rem), 1fr)); gap: var(--space-l) var(--space-xl); }
.ruled-columns__grid > div { padding-top: var(--space-s); border-top: 2px solid var(--color-ink); }
.ruled-columns h3 { margin: 0 0 var(--space-2xs); font: 500 var(--step-1)/var(--leading-heading) var(--font-text); }
.ruled-columns p { margin: 0; max-width: var(--measure); }
```

**Mobile:** `auto-fit` collapses to one column on its own.
**Accessibility:** headings give the structure; the rules are decoration.

### Big numbers (`big-numbers`)

Large figures with short labels.

**Use when:** the brief supplies real figures that matter. Say where each comes from.
**Avoid when:** there are no real statistics. Never invent numbers to fill this pattern.

```html
<section class="big-numbers" aria-labelledby="bn-title">
  <h2 id="bn-title" class="visually-hidden">In numbers</h2>
  <dl class="big-numbers__list">
    <div><dt>Label for the first figure</dt><dd>00</dd></div>
    <div><dt>Label for the second figure</dt><dd>00</dd></div>
    <div><dt>Label for the third figure</dt><dd>00</dd></div>
  </dl>
</section>
```

```css
.visually-hidden { position: absolute; width: 1px; height: 1px; overflow: hidden; clip-path: inset(50%); white-space: nowrap; }
.big-numbers { padding: var(--space-2xl) var(--gutter); }
.big-numbers__list { margin: 0; display: grid; gap: var(--space-xl); }
.big-numbers__list > div { display: flex; flex-direction: column-reverse; gap: var(--space-2xs); border-top: 1px solid var(--color-line-strong); padding-top: var(--space-s); }
.big-numbers dt { color: var(--color-ink-muted); font-size: var(--step--1); }
.big-numbers dd { margin: 0; font: 400 var(--step-display)/var(--leading-tight) var(--font-display); font-variant-numeric: tabular-nums lining-nums; }
@media (min-width: 48em) { .big-numbers__list { grid-template-columns: repeat(3, minmax(0, 1fr)); gap: var(--space-xl) var(--space-l); } }
```

**Mobile:** figures stack, each with its rule.
**Accessibility:** a description list pairs each label with its figure for screen readers, in reading order.

### Timeline rail (`timeline-rail`)

Dated entries along a vertical line.

**Use when:** the content is a sequence in time: a process, a history, a roadmap.
**Avoid when:** the order does not matter. Use [Ruled columns](#ruled-columns-ruled-columns).

```html
<section class="timeline-rail" aria-labelledby="tr-title">
  <h2 id="tr-title">How it went</h2>
  <ol>
    <li><time datetime="2022">2022</time><div><h3>First step</h3><p>What happened, in a plain sentence.</p></div></li>
    <li><time datetime="2023">2023</time><div><h3>Second step</h3><p>What happened, in a plain sentence.</p></div></li>
    <li><time datetime="2024">2024</time><div><h3>Third step</h3><p>What happened, in a plain sentence.</p></div></li>
  </ol>
</section>
```

```css
.timeline-rail { padding: var(--space-2xl) var(--gutter); }
.timeline-rail h2 { margin: 0 0 var(--space-l); font: 400 var(--step-3)/var(--leading-tight) var(--font-display); }
.timeline-rail ol { margin: 0; padding: 0 0 0 var(--space-m); list-style: none; border-left: 2px solid var(--color-line-strong); display: grid; gap: var(--space-l); }
.timeline-rail li { position: relative; display: grid; gap: var(--space-3xs); }
.timeline-rail li::before { content: ""; position: absolute; left: calc(var(--space-m) * -1 - 6px); top: .45em; width: 10px; height: 10px; border-radius: 50%; background: var(--color-accent); }
.timeline-rail time { font: 500 var(--step--1)/1 var(--font-text); letter-spacing: var(--tracking-label); color: var(--color-ink-muted); }
.timeline-rail h3 { margin: 0 0 var(--space-3xs); font: 500 var(--step-1)/var(--leading-heading) var(--font-text); }
.timeline-rail p { margin: 0; max-width: var(--measure); }
@media (min-width: 48em) { .timeline-rail li { grid-template-columns: 7rem minmax(0, 1fr); gap: var(--space-m); } }
```

**Mobile:** date above each entry, the rail on the left.
**Accessibility:** an ordered list with `time` elements. The dot is decoration.

### Marginalia (`marginalia`)

A single reading column with notes set in the margin.

**Use when:** the content is essay-like and has asides: sources, definitions, asides, handwritten notes.
**Avoid when:** there are no real notes. Do not invent asides.

```html
<section class="marginalia" aria-labelledby="mg-title">
  <h2 id="mg-title">An essay heading</h2>
  <div class="marginalia__row">
    <p>The main paragraph sits in the reading column, set to a comfortable line length.</p>
    <aside class="marginalia__note">A note that belongs to this paragraph.</aside>
  </div>
  <div class="marginalia__row">
    <p>The next paragraph continues the argument, with no note of its own.</p>
  </div>
</section>
```

```css
.marginalia { padding: var(--space-2xl) var(--gutter); }
.marginalia h2 { margin: 0 0 var(--space-l); font: 400 var(--step-3)/var(--leading-tight) var(--font-display); }
.marginalia__row { display: grid; gap: var(--space-xs); margin-bottom: var(--space-m); }
.marginalia p { margin: 0; max-width: var(--measure); font-size: var(--step-0); line-height: var(--leading-body); }
.marginalia__note { padding-left: var(--space-s); border-left: 2px solid var(--color-accent); font-size: var(--step--1); color: var(--color-ink-muted); max-width: 22rem; }
@media (min-width: 56em) {
  .marginalia__row { grid-template-columns: minmax(0, 1fr) minmax(0, var(--measure)) minmax(0, 1fr); column-gap: var(--space-l); }
  .marginalia__row > p { grid-column: 2; }
  .marginalia__note { grid-column: 3; align-self: start; }
}
```

**Mobile:** the note sits directly under its paragraph, marked by a rule.
**Accessibility:** an `aside` right after its paragraph keeps reading order; do not move the note out of order with CSS alone.

### Band (`band`)

An edge-to-edge strip with one line and, at most, one link.

**Use when:** you need a pause, a strong claim, or a call to action between denser sections.
**Avoid when:** it would be the third band on the page. Bands lose force when repeated.

```html
<section class="band" aria-labelledby="bd-title">
  <p id="bd-title" class="band__line">One line worth stopping for.</p>
  <a class="band__link" href="#next">Take the next step</a>
</section>
```

```css
.band { display: grid; gap: var(--space-m); justify-items: start; padding: var(--space-2xl) var(--gutter);
  background: var(--color-ink); color: var(--color-bg); }
.band__line { margin: 0; max-width: 20ch; font: 400 var(--step-4)/var(--leading-tight) var(--font-display); text-wrap: balance; }
.band__link { color: inherit; text-underline-offset: .2em; }
.band__link:focus-visible { outline-color: var(--color-bg); }
```

**Mobile:** same layout at the token scale.
**Accessibility:** the inverted colors are the page's own roles, so contrast is the same as the main pair. Make the focus ring visible on the dark ground.

### Two voice (`two-voice`)

Two parallel columns: two languages, a before and after, or two viewpoints.

**Use when:** the content has two equal sides, such as Arabic and English text of the same message.
**Avoid when:** the two sides are not equal. Use a sticky split instead.

```html
<section class="two-voice" aria-labelledby="tv-title">
  <h2 id="tv-title" class="visually-hidden">Two languages</h2>
  <div class="two-voice__side" lang="en"><h3>English heading</h3><p>The message in English, in a sentence or two.</p></div>
  <div class="two-voice__side" lang="ar" dir="rtl"><h3>العنوان بالعربية</h3><p>الرسالة نفسها بالعربية، في جملة أو جملتين.</p></div>
</section>
```

```css
.visually-hidden { position: absolute; width: 1px; height: 1px; overflow: hidden; clip-path: inset(50%); white-space: nowrap; }
.two-voice { display: grid; gap: var(--space-xl); padding: var(--space-2xl) var(--gutter); }
.two-voice__side { padding-top: var(--space-s); border-top: 2px solid var(--color-ink); }
.two-voice h3 { margin: 0 0 var(--space-xs); font: 400 var(--step-3)/var(--leading-heading) var(--font-display); }
.two-voice p { margin: 0; max-width: var(--measure); }
.two-voice__side[dir="rtl"] h3 { letter-spacing: 0; text-transform: none; }
@media (min-width: 48em) {
  .two-voice { grid-template-columns: repeat(2, minmax(0, 1fr)); column-gap: var(--space-2xl); }
}
```

**Mobile:** stacks, in reading order.
**Accessibility:** each side sets its own `lang` and `dir`. Reset letter-spacing and uppercase for Arabic; they break connected scripts.

### Sentence form (`sentence-form`)

A form written as a sentence the visitor completes.

**Use when:** a short contact or booking form on a personable brand.
**Avoid when:** the form is long, legal, or has many required fields. A sentence hides structure.

```html
<form class="sentence-form" aria-labelledby="sf-title" novalidate>
  <h2 id="sf-title" class="visually-hidden">Get in touch</h2>
  <p class="sentence-form__sentence">
    I'm <label class="visually-hidden" for="sf-name">Your name</label><input id="sf-name" name="name" autocomplete="name" placeholder="your name" required>
    and I'd like to talk about
    <label class="visually-hidden" for="sf-topic">Topic</label>
    <select id="sf-topic" name="topic"><option>a new project</option><option>an existing site</option><option>something else</option></select>.
  </p>
  <p class="sentence-form__sentence">
    You can reach me at <label class="visually-hidden" for="sf-email">Your email</label><input id="sf-email" name="email" type="email" autocomplete="email" placeholder="your email" required>.
  </p>
  <p id="sf-status" class="sentence-form__status" role="status"></p>
  <button type="submit">Send</button>
</form>
```

```css
.visually-hidden { position: absolute; width: 1px; height: 1px; overflow: hidden; clip-path: inset(50%); white-space: nowrap; }
.sentence-form { display: grid; grid-template-columns: minmax(0, 1fr); gap: var(--space-m); justify-items: start; padding: var(--space-2xl) var(--gutter); }
.sentence-form__sentence { margin: 0; max-width: 28ch; font: 400 var(--step-4)/1.35 var(--font-display); text-wrap: pretty; }
.sentence-form input, .sentence-form select { font: inherit; color: var(--color-accent); background: none; border: 0;
  border-bottom: 2px solid var(--color-line-strong); border-radius: 0; padding: 0 .1em; max-width: 100%; }
.sentence-form input { width: min(9em, 100%); }
.sentence-form input:focus-visible, .sentence-form select:focus-visible { outline: var(--focus-ring, 2px solid currentColor); outline-offset: var(--focus-offset, 3px); }
.sentence-form__status { margin: 0; min-height: 1.5em; color: var(--color-ink-muted); }
```

**Mobile:** the sentence wraps; inputs keep a fixed minimum width and never exceed the viewport.
**Accessibility:** every field has a real label, even though it is visually hidden, and errors must be announced in the `status` region with a plain explanation. Test with a screen reader; a sentence layout is easy to get wrong.

### Ruled form (`ruled-form`)

A plain, conventional form with labels above underlined fields.

**Use when:** the form is more than two fields, has required inputs, or is legal or transactional.
**Avoid when:** the brand is playful and the form is two lines long. Use the [sentence form](#sentence-form-sentence-form).

```html
<form class="ruled-form" aria-labelledby="rf-title" novalidate>
  <h2 id="rf-title">Get in touch</h2>
  <label class="field"><span>Your name</span><input name="name" autocomplete="name" required></label>
  <label class="field"><span>Your email</span><input name="email" type="email" autocomplete="email" required></label>
  <label class="field"><span>Message</span><textarea name="message" rows="4" required></textarea></label>
  <p id="rf-status" class="ruled-form__status" role="status"></p>
  <button type="submit">Send</button>
</form>
```

```css
.ruled-form { display: grid; grid-template-columns: minmax(0, 1fr); gap: var(--space-m); max-width: 36rem; padding: var(--space-2xl) var(--gutter); }
.ruled-form h2 { margin: 0; font: 400 var(--step-3)/var(--leading-tight) var(--font-display); }
.ruled-form .field { display: grid; gap: var(--space-3xs); }
.ruled-form .field span { font: 500 var(--step--1)/1 var(--font-text); letter-spacing: var(--tracking-label); text-transform: uppercase; color: var(--color-ink-muted); }
.ruled-form input, .ruled-form textarea { font: inherit; color: var(--color-ink); background: none; border: 0;
  border-bottom: 2px solid var(--color-line-strong); border-radius: 0; padding: var(--space-2xs) 0; width: 100%; }
.ruled-form input:focus-visible, .ruled-form textarea:focus-visible { outline: var(--focus-ring, 2px solid currentColor); outline-offset: var(--focus-offset, 3px); }
.ruled-form__status { margin: 0; min-height: 1.5em; color: var(--color-ink-muted); }
.ruled-form button { justify-self: start; }
```

**Mobile:** one column, full-width fields.
**Accessibility:** each label is a visible `label` wrapping its field. Announce validation errors in the `status` region in plain words, say which field, and never rely on color alone. Uppercase labels are for Latin text only; reset `text-transform` and `letter-spacing` for Arabic.

### Pull statement (`pull-statement`)

One sentence pulled out of the flow, set large and offset, with room around it.

**Use when:** the page needs a breath or a turning point and the sentence is worth it.
**Avoid when:** it would be a slogan. If the line could appear on any company's site, cut it.

```html
<section class="pull-statement" aria-labelledby="ps-title">
  <p id="ps-title" class="pull-statement__text">A sentence the page has been building toward.</p>
  <a class="pull-statement__link" href="#next">Continue</a>
</section>
```

```css
.pull-statement { display: grid; gap: var(--space-m); justify-items: start; padding: var(--space-3xl) var(--gutter); }
.pull-statement__text { margin: 0; max-width: 22ch; margin-inline-start: clamp(0rem, 12vw, 10rem);
  font: 400 var(--step-4)/var(--leading-tight) var(--font-display); text-wrap: balance; }
.pull-statement__link { margin-inline-start: clamp(0rem, 12vw, 10rem); color: var(--color-ink); text-underline-offset: .2em; }
```

**Mobile:** the offset shrinks with the viewport and the text stays within the gutters.
**Accessibility:** a statement that is not a heading should not be marked up as one; here it is a paragraph that labels its section.

### Quiet footer (`quiet-footer`)

A plain footer: name, a few links, and the fine print.

**Use when:** the brand is restrained, or the wordmark is long or already prominent in the header.
**Avoid when:** the page already feels flat and needs a strong ending. Use the [finale footer](#finale-footer-finale-footer).

```html
<footer class="quiet-footer">
  <p class="quiet-footer__name">Name, place</p>
  <nav class="quiet-footer__links" aria-label="Footer">
    <a href="#top">Back to top</a>
    <a href="#contact">Contact</a>
  </nav>
  <p class="quiet-footer__fine">Fine print and year.</p>
</footer>
```

```css
.quiet-footer { display: grid; gap: var(--space-s); padding: var(--space-l) var(--gutter); border-top: 1px solid var(--color-line-strong); font-size: var(--step--1); }
.quiet-footer p { margin: 0; }
.quiet-footer__links { display: flex; flex-wrap: wrap; gap: var(--space-2xs) var(--space-m); }
.quiet-footer__links a { color: var(--color-ink); text-underline-offset: .2em; }
.quiet-footer__fine { color: var(--color-ink-muted); }
@media (min-width: 48em) {
  .quiet-footer { grid-template-columns: 1fr auto 1fr; align-items: baseline; }
  .quiet-footer__fine { text-align: end; }
}
```

**Mobile:** stacks in reading order.
**Accessibility:** a labelled `nav` landmark. For right-to-left pages, `text-align: end` follows the writing direction.

### Specimen grid (`specimen-grid`)

A dense grid of small, equal cells separated by hairlines, like a specimen sheet.

**Use when:** many small items: a set of marks, products, glyphs, tools, formats.
**Avoid when:** each item needs a paragraph.

```html
<section class="specimen-grid" aria-labelledby="sp-title">
  <h2 id="sp-title">The set</h2>
  <ul class="specimen-grid__cells">
    <li><span class="glyph" aria-hidden="true">A</span><span class="label">First</span></li>
    <li><span class="glyph" aria-hidden="true">B</span><span class="label">Second</span></li>
    <li><span class="glyph" aria-hidden="true">C</span><span class="label">Third</span></li>
    <li><span class="glyph" aria-hidden="true">D</span><span class="label">Fourth</span></li>
    <li><span class="glyph" aria-hidden="true">E</span><span class="label">Fifth</span></li>
    <li><span class="glyph" aria-hidden="true">F</span><span class="label">Sixth</span></li>
  </ul>
</section>
```

```css
.specimen-grid { padding: var(--space-2xl) var(--gutter); }
.specimen-grid h2 { margin: 0 0 var(--space-l); font: 400 var(--step-3)/var(--leading-tight) var(--font-display); }
.specimen-grid__cells { margin: 0; padding: 0; list-style: none; display: grid; gap: 1px; background: var(--color-line);
  border: 1px solid var(--color-line); grid-template-columns: repeat(auto-fill, minmax(min(100%, 8rem), 1fr)); }
.specimen-grid li { display: grid; place-items: center; gap: var(--space-2xs); aspect-ratio: 1; background: var(--color-bg); padding: var(--space-s); }
.specimen-grid .glyph { font: 400 var(--step-4)/1 var(--font-display); }
.specimen-grid .label { font-size: var(--step--1); color: var(--color-ink-muted); }
```

**Mobile:** `auto-fill` gives two columns at 320 px and adds more as space allows.
**Accessibility:** if the glyph is the content, expose it as text and hide only the decoration.

### Finale footer (`finale-footer`)

A large wordmark and a short set of links to end the page.

**Use when:** the brand name or a short phrase is itself worth showing large.
**Avoid when:** the name is long. A wordmark that has to shrink to fit loses the effect.

```html
<footer class="finale-footer">
  <p class="finale-footer__mark" aria-hidden="true">Studio</p>
  <nav class="finale-footer__links" aria-label="Footer">
    <a href="#top">Back to top</a>
    <a href="#contact">Contact</a>
    <a href="#work">Work</a>
  </nav>
  <p class="finale-footer__fine">Fine print, place, and year.</p>
</footer>
```

```css
.finale-footer { display: grid; gap: var(--space-l); padding: var(--space-2xl) var(--gutter) var(--space-l); border-top: 1px solid var(--color-line-strong); }
.finale-footer__mark { margin: 0; font: 400 min(22vw, 14rem)/.85 var(--font-display); letter-spacing: var(--tracking-display); overflow-wrap: normal; }
.finale-footer__links { display: flex; flex-wrap: wrap; gap: var(--space-s) var(--space-l); }
.finale-footer__links a { color: var(--color-ink); text-underline-offset: .2em; }
.finale-footer__fine { margin: 0; font-size: var(--step--1); color: var(--color-ink-muted); }
```

**Mobile:** the wordmark scales with the viewport; links wrap.
**Accessibility:** the wordmark repeats the brand name, so it is hidden from assistive technology; the real name stays in the header. Links keep readable text and focus styles.

### Long read (`long-read`)

One reading column at a comfortable measure, with a larger opening paragraph and a quote that breaks out wider than the text.

**Use when:** the section is an argument or a story that is meant to be read in order, and the words are good enough to carry it.
**Avoid when:** the content is a set of parallel points or something to scan. A column of prose hides structure that a list would show.

```html
<section class="long-read" aria-labelledby="lr-title">
  <h2 id="lr-title">The section in one line</h2>
  <p class="long-read__lede">An opening paragraph, set larger, that says plainly what this part of the page is about.</p>
  <p>A body paragraph that continues the explanation at a length people will actually read.</p>
  <blockquote class="long-read__pull"><p>One sentence from the text that is worth saying twice.</p></blockquote>
  <p>A closing paragraph that finishes the thought.</p>
</section>
```

```css
.long-read { display: grid; grid-template-columns: minmax(0, 1fr) min(36rem, 100%) minmax(0, 1fr); row-gap: var(--space-m); padding: var(--space-2xl) var(--gutter); }
.long-read > * { grid-column: 2; margin: 0; }
.long-read h2 { font: 400 var(--step-3)/var(--leading-tight) var(--font-display); }
.long-read__lede { font-size: var(--step-1); line-height: var(--leading-heading); }
.long-read__pull { grid-column: 1 / -1; justify-self: center; width: min(48rem, 100%); padding-block: var(--space-m); border-block: 1px solid var(--color-line); }
.long-read__pull p { margin: 0; font: 400 var(--step-2)/var(--leading-tight) var(--font-display); }
```

**Mobile:** the column fills the width; the quote is the same width as the text.
**Accessibility:** a real heading and real paragraphs, so reading order is the visual order. The pull quote repeats text from the section; if it is purely decorative, give it `aria-hidden="true"` so screen readers do not hear it twice.

### Spec table (`spec-table`)

Terms on the left and what each means on the right, ruled like a data sheet.

**Use when:** the content is a set of named things with a short definition each: features, commands, terms, opening hours, specifications.
**Avoid when:** the items need images, or each needs more than a couple of sentences.

```html
<section class="spec-table" aria-labelledby="st-title">
  <h2 id="st-title">What it does</h2>
  <dl class="spec-table__list">
    <div><dt>First term</dt><dd>What the first thing is or does, in one plain sentence.</dd></div>
    <div><dt>Second term</dt><dd>What the second thing is or does, in one plain sentence.</dd></div>
    <div><dt>Third term</dt><dd>What the third thing is or does, in one plain sentence.</dd></div>
  </dl>
</section>
```

```css
.spec-table { padding: var(--space-2xl) var(--gutter); }
.spec-table h2 { margin: 0 0 var(--space-l); font: 400 var(--step-3)/var(--leading-tight) var(--font-display); }
.spec-table__list { margin: 0; border-top: 2px solid var(--color-ink); }
.spec-table__list > div { display: grid; gap: var(--space-2xs); padding-block: var(--space-s); border-bottom: 1px solid var(--color-line); }
.spec-table dt { font: 500 var(--step-1)/var(--leading-heading) var(--font-text); }
.spec-table dd { margin: 0; max-width: 40rem; color: var(--color-ink-muted); }
@media (min-width: 48em) {
  .spec-table__list > div { grid-template-columns: minmax(0, 1fr) minmax(0, 2fr); gap: var(--space-l); align-items: baseline; }
}
```

**Mobile:** each term sits above its definition.
**Accessibility:** a description list, so each term is announced with its definition. Wrapping each pair in a `div` is valid HTML and keeps the pairs together for styling.

### Disclosure list (`disclosure-list`)

Each item is a heading that opens to show its detail, built on the native `details` element.

**Use when:** there are several steps, questions, or features and readers want one or two of them, not all of them.
**Avoid when:** readers need to compare or scan every item, or the content is short. Never hide what most visitors came for (prices, opening hours, the install command) behind a click.

```html
<section class="disclosure-list" aria-labelledby="dl-title">
  <h2 id="dl-title">How it works</h2>
  <details open><summary>First step</summary><p>What happens in the first step, in a sentence or two.</p></details>
  <details><summary>Second step</summary><p>What happens in the second step, in a sentence or two.</p></details>
  <details><summary>Third step</summary><p>What happens in the third step, in a sentence or two.</p></details>
</section>
```

```css
.disclosure-list { max-width: 52rem; padding: var(--space-2xl) var(--gutter); }
.disclosure-list h2 { margin: 0 0 var(--space-l); font: 400 var(--step-3)/var(--leading-tight) var(--font-display); }
.disclosure-list details { border-top: 1px solid var(--color-line); }
.disclosure-list details:last-of-type { border-bottom: 1px solid var(--color-line); }
.disclosure-list summary { cursor: pointer; padding-block: var(--space-s); font: 500 var(--step-1)/var(--leading-heading) var(--font-text); }
.disclosure-list summary:focus-visible { outline: var(--focus-ring); outline-offset: var(--focus-offset); }
.disclosure-list details p { margin: 0 0 var(--space-m); max-width: 40rem; color: var(--color-ink-muted); }
```

**Mobile:** unchanged; the rows are already full width.
**Accessibility:** `details` and `summary` are keyboard-operable and announce their open state without JavaScript. Open the first item so the pattern is visibly interactive, and keep the summary text meaningful on its own.

## How these are kept honest

- `python3 -m unittest scripts.test_composition` checks that every pattern has the same parts, that the patterns here match [`scripts/data/composition-patterns.json`](../scripts/data/composition-patterns.json) (which `scripts/diverge.py` reads), and, in Chromium, that each skeleton renders at 320, 768, and 1440 px with no sideways overflow and no errors. The browser part needs Playwright.
- That verifies structure and layout. It does not verify taste, content fit, or other browsers. A pattern that passes can still be the wrong choice for a project.
