I built the Hollow Oak Studio portfolio as a single page in `/work/site/`, made of `index.html`, `styles.css` and `main.js`. It's plain HTML, CSS and JavaScript with no build step. Fonts come from Google Fonts (Young Serif and Host Grotesk), with system fallbacks. I didn't build separate project detail pages.

**Creative direction**
- **Big idea:** "Hollow" is the empty centre of an oak's growth rings. The ambition level is expressive.
- **Signature moment:** a large set of concentric rings in the hero draws itself in on load. The rings then slowly turn and swell as you scroll. The headline sits beside the empty centre.
- **Type and colour:** Young Serif for display and Host Grotesk for text. The palette is a dark bark ground, bone-coloured ink and one muted lichen-green accent.
- **Page order:**
  - a statement hero
  - an index list of the four projects
  - four alternating project panels
  - a ruled three-column services section
  - a large "Open for projects from January" statement
  - a footer built around the email address and an outlined "Hollow Oak" wordmark
- **No photography:** each project gets a drawn graphic built from its own facts in the brief:
  - Marrow: a hand-cut wordmark on warm paper.
  - The Long Table: large "Book" type beside a single empty photograph frame.
  - Field Notes from the Estuary: two-colour text lines with handwritten marginalia in the wide margins.
  - Northlight Archive: a timeline.
- **Labelling:** the page states that these are illustrations drawn from each project's brief, not screenshots of the finished work.
- **Facts:** no clients, awards, testimonials, team names or prices were invented. Services copy is limited to the three services you gave, with short descriptions I wrote.
- **Rejected defaults:** I passed on cream paper with a terracotta accent and a generic serif. I also dropped a luxe-serif pairing (Prata) and a rose-on-cool-paper palette that the divergence script dealt me.

**Motion**
- Scrolling is native `scroll-behavior: smooth`, with no scrolling library and no scroll hijacking.
- Content reveals as you scroll, and the ring animation runs only when the browser allows motion. Under `prefers-reduced-motion`, the animations are off and everything is visible. Without JavaScript the content is visible by default.

**Checks I ran**
- `evals/check_site.py` passed 31 checks with 0 failures and 0 warnings. It covers horizontal overflow at 320, 768 and 1440 pixels wide, semantics, contrast, keyboard focus, content without JavaScript, reduced motion and links.
- I looked at the 1440 and 320 full-page screenshots and the first-viewport screenshot (`frame-0.png`). That led to three fixes: the Long Table graphic had overlapping text, the email address broke across lines at 320 pixels, and the footer wordmark was cropped. The tool re-passed after those fixes, but I did not look at the screenshots again after the Long Table and footer-wordmark fixes.
- I did not test with a real screen reader, on real touch devices, or with mouse-wheel and trackpad feel. I did not check the console or failed network requests separately, and the Google Fonts load was not confirmed.

**Research:** thin. I fetched two gallery home pages, siteinspire.com and minimal.gallery. They are galleries rather than studio sites, so I couldn't read typography or interaction details from them. I did not run `analyze_site.py` teardowns on any reference.

| Reference | Observed | Adapted | Why |
|---|---|---|---|
| siteinspire.com | Grid of screenshot previews; filter navigation | Rejected the thumbnail grid in favour of a plain list index | The brief has no images |
| minimal.gallery | Repeated card grid with plain stacked lists | Used stacked, ruled lists instead of cards | Keeps the page quiet and avoids a card-grid look |

**Known limitations:**
- The graphics are my illustrations, so they would be replaced by real project imagery.
- Young Serif and Host Grotesk need the CDN to load.