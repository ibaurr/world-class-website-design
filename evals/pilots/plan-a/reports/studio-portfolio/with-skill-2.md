I've built the Hollow Oak Studio portfolio as a single static page in `/work/site/` (`index.html`, `styles.css`, `main.js`). It uses no build step and no JavaScript libraries.

**Creative direction**
- **Ambition level:** expressive.
- **Big idea:** a hollow oak seen as a cross-section. Each project is a growth ring, and the work spans two years, 2023 and 2024.
- **Signature moment:** the hero draws about 17 hand-wobbled rings outward from a hollow centre. As you scroll, the rings slowly rotate and open up.
- **Ground:** a dark bark ground (`#130f07`) with moss green (`#7fa886`) as the single accent, so the dark page feels like the inside of the tree.
- **Type:** Fanwood Text for display and reading, Schibsted Grotesk for small labels, and Reenie Beanie for the handwritten marginalia. Fonts load from Google Fonts with system fallbacks.
- **Project plates:** each project gets its own composition built from type, colour and layout, with no photography.
  - Marrow is a tilted sheet of warm paper with a large serif wordmark and a stamp.
  - The Long Table is oversized type with a row of place-setting dots and two page outlines that each hold an empty "one photograph" frame.
  - Field Notes is a two-colour spread (navy and red) with wide margins and handwritten notes.
  - Northlight is a working timeline with a range slider that moves a highlighted frame.
- **Rest of the page:** an index list of the four projects, a studio section with three real numbers (4 people, 3 kinds of work, January) and the three services, and a contact band with a `mailto:` link.
- **Facts:** everything on the page comes from the brief. No testimonials, awards, team names or prices. The Northlight and Marrow plates are labelled as illustrations, not real work.

**Directions considered**
- **Obvious default I dropped:** cream ground, Fraunces, peach accent, and a hero → work → studio → contact sequence.
- **Direction A (dealt by `diverge.py`):** Italiana with a lime accent. I rejected it because its thin display face works against a studio that makes "quiet but memorable" work.
- **Direction B:** Fanwood Text on a dark warm ground with a green accent. I took its type and palette.
- **Direction C:** Atkinson Hyperlegible with magenta. I rejected it because it reads as civic.

**Motion**
- Scrolling uses the browser's native smooth scrolling. There is no scroll hijacking and no pinned sections.
- Content fades up as it enters view, but only when JavaScript is running, so it stays visible if the script fails.
- Under `prefers-reduced-motion`, all animation stops and the content shows in its final state.

**References:** no external reference sites were inspected, so the table is "No external reference verified". The direction came from the brief and the skill's divergence tool.

**Checks I ran**
- The skill's `check_site.py` (31 checks) ended with 31 passed, 0 warnings and 0 failures. It covers overflow at 320, 768 and 1440px, semantics, contrast, keyboard focus, content without JavaScript, reduced motion, links and touch targets.
- It first caught three problems, which I fixed: sideways scroll at 320px, low contrast on the stamp, and low contrast on the footer wordmark.
- Chromium screenshots at 1440 and 390px showed no console errors. They also caught a clipped Marrow wordmark and a clipped Long Table headline on mobile, both fixed. I looked at the 1440px full page, the 1440px Marrow plate and the 390px full page before the final fixes, then re-ran only the automated check.

**Not tested**
- No real screen reader, no real touch or trackpad, and no Safari or Firefox.
- Google Fonts could not be confirmed to load in this sandbox, so what I saw may be the fallback fonts.
- I didn't re-inspect the Long Table and stamp fixes visually after the last change.
- The contrast check could not measure 6 text elements that sit on gradients or images, so those are unverified.
- There are no project detail pages.