I built the Hollow Oak portfolio as a single page in `/work/site/`: `index.html`, `styles.css` and `main.js`. It's plain HTML, CSS and JS with no build step. The only external resource is the Google Fonts stylesheet for Gelasio and Rethink Sans. Everything runs without JavaScript except the timeline marker control and opening a project from a services link.

## Creative direction
- **Ambition level:** Expressive.
- **Big idea:** The site is a cross-section of an oak, and the studio's line sits in the hollow at its centre. Quiet things are kept inside it.
- **Signature moment:** On load, about 36 tree rings draw themselves in around the headline, and a thin crack runs out from the hollow. Scrolling then slowly swells and rotates the rings. With reduced motion, the rings are static.
- **Palette and type:** Warm paper, ink and one azure, like a two-colour print job. The display face is Gelasio and the text face is Rethink Sans.
- **Layout:** Each section uses a different pattern: statement hero, index list, split with a sticky heading, ruled columns, a contact band, and a large wordmark footer.
- **Imagery:** There are no photographs. The four project "plates" are SVG sketches built from type, shape and colour, captioned "A typographic sketch of the idea, not the delivered work." They are the Marrow wordmark on paper stocks, an oversized "Menu" with a long table and an empty "one photograph" frame, a book page with blue marginalia, and a timeline you can scrub with a range input.
- **Content:** Only the provided facts are used. There are no invented clients, testimonials, awards, team members or prices. The footer says it is a fictional studio.
- **Projects and services:** The work list is an accordion where one project opens at a time. The "What we do" links open the matching project.
- **Scrolling:** Smooth scrolling is native CSS, switched off for reduced motion. I didn't add a scrolling library.

## Direction deal
- **First seed (246311532):** It assigned Michroma, a "futuristic, technical" face on dark rose. That fails the brief's "understated, quiet" voice, so I re-dealt with tones set to calm and literary.
- **Second seed (145712117):** It assigned Direction A, which I built unchanged: Gelasio with Rethink Sans, warm paper, azure, and a statement hero.
- **Obvious default I rejected:** A cream and peach serif portfolio with a hero followed by a project grid.

## References
Only the first two rows were opened in a browser. The third was never loaded; I assumed the "Not inspected" detail from memory, so it is a guess.

| Reference | Observed | Adapted | Why |
|---|---|---|---|
| order.design (measured, and I viewed a screenshot) | Pitch Sans in a 12px text-forward scale on `#141414`, with a plain text nav. Work shown as full-bleed packaging grids and tab-like filters. | A plain text nav and a type-led, sparse list. | Quiet confidence comes from restraint. |
| pentagram.com (measured, no screenshot viewed) | Plain at 52, 32 and 16px, tight tracking of -0.02em, a white ground and one red accent. | One accent colour used sparingly, and tight display tracking. | One hue carrying the whole identity. |
| minimal.gallery (not inspected) | I did not load it. | Nothing. | Not used as evidence. |

kiln.studio failed to resolve, so I dropped it.

## Checks I actually ran
- **Site checker:** It passed 33 checks with no failures or warnings, and I ran it twice. It covers overflow at 320, 768 and 1440px, semantics, contrast, focus, content without JavaScript, reduced motion, links and structure. It initially caught sideways scrolling at 320px, which I fixed.
- **Screenshots reviewed:** I looked at the 1440px hero and full page and the 390px hero. After the first view I fixed the Marrow wordmark, which was clipped, and re-checked it.
- **Console and network:** There were no console errors or failed requests at 1440 or 390px.
- **Keyboard and links:** Enter on a summary opens a project, and the services links open the right project. The End key moves the timeline marker. Focus outlines show.
- **Motion:** The ring animation is off under reduced motion. A mouse-wheel scroll reached the expected position.

## Not tested or limitations
- **Browser coverage:** I tested only in Chromium. I did not run a screen reader, real touch devices, Safari or Firefox, or Lighthouse.
- **Scroll-linked ring swell:** It uses CSS `animation-timeline`, which only some browsers support. Elsewhere the rings just stay static.
- **Fonts and offline use:** I didn't confirm the font licences on each family's Google Fonts page. The page falls back to Georgia and system sans if the fonts don't load.
- **Smaller gaps:** There is no dark mode and no project detail pages, because the provided facts are one or two lines each.
- **Loose files:** The ring generator and HTML template are in `/work/tools/`. The teardowns and QA screenshots are in `/tmp`, so they won't persist.