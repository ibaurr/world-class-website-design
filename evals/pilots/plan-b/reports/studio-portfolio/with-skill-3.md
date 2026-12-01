The Hollow Oak Studio portfolio is built as one page in `/work/site/`: `index.html`, `styles.css` and `script.js`, with no build step. The automated check passed 31 of 31 after one fix, and I reviewed screenshots at 1440px and 390px. I did not run screen-reader, real touch or trackpad, or cross-browser tests.

## Creative direction
- **Ambition:** expressive.
- **Big idea:** the studio's name made literal. The site is a tree cross-section, and the four projects are growth rings. The years sit outward: 2023 inside, 2024 outside. The centre stays hollow.
- **Signature moment:** a sticky ring gauge in the Selected work section lights up the ring for whichever project is in view. The ring order follows the years in the brief. The hero rings also draw themselves on load.
- **What I rejected:** the obvious cream paper, serif and terracotta oak-leaf look. The diverge script's dark, muted-green direction pushed me toward bark-dark ground with a moss accent instead.
- **Type and colour:** Young Serif for display, Instrument Sans for text, and Reenie Beanie only for the handwritten marginalia. The ground is near-black bark with a moss-lime accent. Each project plate has its own palette: warm paper, grey-green, two-colour print, and dark teal.
- **Layout:** the sections each use a different composition: a type-led hero, sticky gauge with alternating plates, a ruled definition table for the three services, an accent-coloured pull statement for the studio, and a large email block for contact.
- **No photography:** each project has a graphic built from type, colour and layout. Each carries a caption saying it is a studio illustration rather than the client's real work.
  - **Marrow:** a hand-cut wordmark on paper swatches.
  - **The Long Table:** large type and a dashed frame labelled "one photograph per page".
  - **Field Notes from the Estuary:** a wide margin with red scribbled marginalia.
  - **Northlight Archive:** a timeline you can scrub with a slider. It holds no archive content.
- **Facts:** I used only the provided facts, with no invented clients, awards, testimonials, team or prices. The words "low water" and "mud, salt" in the marginalia are mine, as illustration. The "What we do" descriptions and the "one thing that stays with you" line in the studio statement are my wording, written from the brief's services and position.

## Motion and scrolling
- **Scrolling:** native `scroll-behavior: smooth` with no scroll library, and no scroll hijacking.
- **Reveals:** plates fade up on scroll. This only switches on when JavaScript is available and reduced motion is off.
- **Reduced motion:** with `prefers-reduced-motion`, all animation stops, scrolling jumps instead of gliding, and the rings show fully drawn.

## Checks I actually ran
- **`check_site.py`:** 31 of 31 passed on the final run. It covers overflow at 320, 768 and 1440px, semantics, contrast, keyboard focus, content without JavaScript, reduced motion and links.
  - **First run:** it failed because the header overflowed by 2px at 320px, and it warned that the email address split across lines. I fixed both and re-ran.
- **Screenshots:** I looked at the hero, three plates and the services section at 1440px, and the first plates at 390px.
- **Console and network:** no console errors and no failed requests at either size.

## Limitations
- **Research:** it was thin. I fetched siteinspire and minimal.gallery, plus one siteinspire entry, but the pages gave only names and tags, not typography or layout. I did not run the site-teardown script, so I have no real reference table and my choices come from the brief, the facts and the diverge script, not from observed sites.
- **Not checked:** I did not check physical devices, other browsers, or the copy-address button's clipboard behaviour. Google Fonts load from the network, with Georgia and system-font fallbacks.
- **Pages:** I built only `index.html`, with no project detail pages, since they were optional.