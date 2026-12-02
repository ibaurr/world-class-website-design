I built the Hollow Oak Studio portfolio as a single page, `site/index.html`, with `styles.css` and `main.js` beside it. It's plain HTML, CSS and JavaScript with no build step, no CDN libraries and no image files.

**Creative direction.** The studio's name suggests a tree cross-section, so the hero is a field of tree rings around a hollow centre. The rings draw themselves in and slowly scale as you scroll. Two rust-coloured rings stand for the two project years, 2024 and 2023. The palette is warm paper, oak-brown ink and one rust accent. Type is a serif stack with large, tight headlines. Since there are no photographs, each project gets its own drawn cover (SVG):
- **Marrow:** a hand-cut-looking italic wordmark on warm paper, next to a ring with a hollow centre.
- **The Long Table:** oversized type above a long table with a row of place settings.
- **Field Notes from the Estuary:** a two-colour book spread with wide margins and rust marginalia scribbles.
- **Northlight Archive:** a tick-mark timeline with a marker that follows your pointer.

The page runs from the hero through the four projects, a dark "What we do" band, the studio, and a rust contact block with the email.

**Content.** Everything comes from the provided facts. There are no invented clients, testimonials, awards, team names or prices. The footer says the studio is fictional. The studio line "We'd rather you remember one thing than skim ten" is my own wording in the stated voice, not a provided fact. I didn't build project detail pages, because the brief makes them optional.

**Accessibility.**
- The page has a skip link, landmarks and a heading hierarchy.
- Focus rings are visible.
- Each project cover is an SVG with a title and description.
- Decorative rings are hidden from screen readers.
- Motion is switched off under `prefers-reduced-motion`.
- The layout stacks on small screens.

**Checks I ran.**
- I loaded the page in headless Chromium at 1366px and 375px wide.
- There were no console or page errors.
- There was no horizontal overflow at either width.
- I looked at full-page screenshots of both and the layout held up.
- After the screenshots I fixed one caption that made a wrong tree-ring claim. I didn't re-render after that text-only change.

**Checks I didn't run.**
- No automated accessibility audit, such as axe.
- No screen-reader or keyboard walkthrough.
- No Firefox or Safari testing.
- I didn't measure contrast. I only estimated it by eye, and the white-on-rust and paper-on-ink pairs look comfortably above the 4.5:1 minimum.
- The hand-cut edge on the Marrow wordmark uses an SVG displacement filter, which I only saw in Chromium.