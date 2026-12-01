I built the Hollow Oak Studio portfolio as one static page in `/work/site/`: `index.html`, `styles.css` and `main.js`. It has no build step and no libraries. Fonts load from Google Fonts, so they aren't version-pinned.

## Creative direction
- **Ambition:** expressive.
- **Big idea:** the page is a hollow oak. You look into the trunk, and the work is inside.
- **Signature moment:** the hero is a dark bark panel with a round knothole cut in it, showing paper with tree-ring lines behind. As you scroll, the hole widens and eats the headline until the whole viewport is paper, and the work index follows. It follows the scroll position directly, with no scroll-jacking. On small screens the hole sits under the headline instead of beside it.
- **Rejected default:** I rejected cream paper, a terracotta accent and a serif-led template layout. I dealt alternative directions with the skill's `diverge.py`. I took the type approach from one (Besley with Geologica) and the bark-and-lichen colour from another, and dropped the card grids.
- **Type and colour:** Besley for display, Geologica for text. Bark near-black, paper, and a lichen green accent.
- **No photography:** each project is drawn from its provided description.
  - **Marrow:** stacked paper stocks and a rough-cut wordmark.
  - **The Long Table:** two large-type page layouts with empty photo slots, plus a plan of the table.
  - **Field Notes:** a two-colour spread with wide margins and rust marginalia.
  - **Northlight Archive:** a timeline sketch you can scrub with the keyboard.
  - Captions say they are illustrations, not the delivered work.
- **Page structure:** the work is a table-of-contents index, then four case layouts that each differ, then the studio and services section, then contact. Contact has a mailto link and a copy-address button. The footer says the studio is fictional.
- **Facts only:** no invented clients, awards, testimonials, people, prices or addresses. The services copy is derived from the provided facts.
- **Motion:** smooth anchor scrolling is native, with no scroll library. Content fades in as it scrolls into view. Reduced motion turns off the hero scroll runway and the fade-ins.

## Checks I actually ran
- **Skill checker** (`check_site.py`), run twice. It found a 320px horizontal overflow on the first run, which I fixed. The second run passed 31 of 31, covering overflow at 320, 768 and 1440, semantics, contrast, focus, no-JS content, reduced motion and links.
- **My own Playwright runs:**
  - **Screenshots:** I viewed desktop (1440) and mobile (390) at several scroll positions, which led to the hero text collision fix and the Field Notes marginalia fix.
  - **Console:** no console errors on either size.
  - **Keyboard:** Tab order is sensible, and arrow keys on the timeline slider update "Frame 3 of 9" and its value text.
  - **Reduced motion:** the hero returns to a normal one-screen height and content is visible.
  - **No JavaScript:** content is visible, and the timeline sketch is hidden.

## Not done
- **Reference research:** no external reference sites were inspected, so I have no reference-comparison table to give. The direction comes from the brief and the skill's divergence step.
- **Final screenshot review:** I didn't re-review the full set after the last Field Notes edit. I only re-ran the automated check.
- **Not tested:** real touch devices, trackpad feel, screen readers (VoiceOver, NVDA), Safari and Firefox, and the copy button's clipboard permission behaviour.
- **Not built:** project detail pages, which were optional.