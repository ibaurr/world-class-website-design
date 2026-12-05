---
name: world-class-website-design
description: Research, design, redesign, and implement distinctive, high-quality websites. Use when creating a new website, redesigning an existing website, improving a website's visual design or UX, or adding polished motion and scrolling experiences.
---

# World-Class Website Design

## Purpose

Create distinctive, thoughtful, production-quality websites through a research-led design process and careful implementation.

This skill applies to both:
- **Redesigns:** Improve an existing website while preserving its identity, positioning, content, routes, and working functionality unless there is a clear reason to change them.
- **New websites:** Establish an original creative direction based on the product, audience, and requirements rather than defaulting to a generic template.

The goal is not to imitate a design gallery. It is to produce a coherent, memorable experience with excellent craft.

## Core principles

1. **Understand before changing.** Learn what the product or company does, who it serves, and what the website needs to achieve.
2. **Research before designing.** Inspect relevant references and identify useful design decisions; do not copy layouts or visual identities.
3. **Give every project its own identity.** Do not reuse the same visual direction, hero layout, section sequence, or decorative style across unrelated projects.
4. **Design with purpose.** Every section, animation, image, and interaction should support communication, usability, or brand character.
5. **Balance originality and clarity.** Be visually ambitious without making the website confusing or difficult to use.
6. **Build, inspect, and refine.** A design is not complete until the actual implementation has been reviewed at realistic viewport sizes.

## This skill's files

The scripts and references named below are in this skill's folder: `${CLAUDE_SKILL_DIR}`. If that still reads as a variable, your agent did not fill it in; use the folder that holds this SKILL.md. The reference files write that folder as `<skill>`. Run the scripts by their full path with the project as your working folder, so what they write (`deals.jsonl`, `teardown/`, `qa/`) stays in the project. Never write into the skill's folder: an update replaces it.

## Workflow

### 1. Discover the project

Before editing files:

- Inspect the repository structure, framework, package manager, dependencies, scripts, and existing conventions.
- Run the existing project when possible and inspect the current rendered website.
- Review all relevant pages, routes, navigation, forms, calls to action, and interactive states.
- Understand the product, audience, positioning, value proposition, brand voice, and conversion goals.
- Identify existing assets, fonts, colors, design tokens, components, and integrations.
- For a redesign, treat the existing website and project materials as the source of truth. Do not invent product claims or remove important content and functionality without justification.

If essential information is unavailable, make conservative assumptions and clearly distinguish them from verified facts. Ask a question only when the missing information blocks meaningful progress.

### 2. Research visual references

Web research is available whenever you have a web search or web fetch tool, a browser, or a shell with network access. If any of these exists, this step is required, not optional: inspect a varied selection of high-quality websites before choosing a direction. In the [Plan A batch](https://github.com/ibaurr/world-class-website-design/blob/main/evals/pilots/plan-a/README.md), every with-skill build had web search and fetch and none of them did this step. Useful discovery sources include:

- https://www.awwwards.com/websites/
- https://www.siteinspire.com/
- https://www.siteofsites.co/
- https://curated.design/
- https://land-book.com/
- https://recent.design/
- https://minimal.gallery/
- https://www.landingfolio.com/
- https://saaslandingpage.com/
- https://www.lapa.ninja/
- https://www.framer.com/startups/ycombinator

The galleries are for finding references, not for being them: open the real sites they list, and never cite a gallery page as a reference. A web fetch tool returns a page's text without its styles, so it cannot show typography, colour, or layout; do not describe a site's type or colour from fetched text. When a shell with Python and Playwright is available (the site checker needs the same), measure two or three of the real sites you chose with `python3 "${CLAUDE_SKILL_DIR}/scripts/analyze_site.py" <url> --out teardown/<name>`, run from the project folder so the teardowns stay in it, never in `/tmp`: a measurement whose output was not kept cannot be checked, and in [Plan C](https://github.com/ibaurr/world-class-website-design/blob/main/evals/pilots/plan-c/README.md) two of nine builders said they measured and kept nothing. It records the fonts, type scale, colors, spacing, CSS motion timing, detected libraries, and scroll-depth screenshots the page actually renders. Look at the screenshots, and if a site will not load, choose another. Treat the numbers as evidence for the table, not as a spec to copy, and see [design research](references/design-research.md) for its limits. In the [Plan B batch](https://github.com/ibaurr/world-class-website-design/blob/main/evals/pilots/plan-b/README.md), every builder fetched pages, five of nine fetched gallery pages instead of sites, and only one measured a site, so most tables described type and colour that nobody had seen.

Study:
- Art direction and brand expression.
- Composition, grids, spacing, and visual rhythm.
- Typography, hierarchy, and readable line lengths.
- Color, contrast, borders, surfaces, and texture.
- Hero sections and first-impression experiences.
- Navigation and information architecture.
- Product demonstrations and visual storytelling.
- Photography, illustration, 3D, and other assets.
- Motion, transitions, and interaction details.
- Responsive behavior.

Select references for specific reasons. Do not reproduce another site's distinctive design wholesale.

**Required research output:** Before implementing, produce a small **reference-comparison table** with columns `Reference (URL)`, `Observed`, `Adapted`, and `Why`. Usually include 2–4 genuinely inspected references. Explain exactly which idea is useful, how it will be transformed for this brand, and why. Distinguish direct observations from assumptions. For each measured reference, `Observed` names its display and text fonts and its main colours from `teardown.md`; say which references were measured and which were only read as text. Only if none of those tools exists, write "No external reference verified", name what was missing, and make a brief table based only on locally accessible project examples, explicitly labeling them as such. Time, cost, or a brief without photographs are not reasons to skip it. Follow [design research](references/design-research.md).

If external browsing is unavailable, do not claim to have inspected these galleries. Work from available project context and state the limitation when relevant.

### 3. Establish creative direction

Before implementation, form a clear design direction appropriate to this specific brand and audience.

Define:
- The intended feeling and personality.
- Visual concept and art direction.
- Typography approach and hierarchy.
- Color palette and contrast strategy.
- Layout and grid principles.
- Image and illustration direction.
- Component and surface language.
- Motion principles.
- The relationship between brand expression and usability.

Use the existing identity as a starting point for redesigns. Preserve recognizable brand elements when they remain effective, but improve weak or inconsistent execution.

Record a concise creative-direction brief before implementation: audience, primary task/conversion, tone, visual concept, typography, color, layout, imagery, and motion. Use it to critique the rendered result. For typography—including font loading, fluid type scales, readable line lengths, localization, and RTL layouts—consult [typography](references/typography.md). For typeface choices, type-led art direction, and building a visual language without photography, see [art direction](references/art-direction.md). Write the brief using the [brief template](references/templates/brief.md).

Also choose an **ambition level** (restrained, expressive, or experimental), state the **big idea** in one sentence, and, for expressive or experimental projects, specify one **signature moment**. Add all three to the brief and use them to judge the rendered result. Follow [creative ambition](references/creative-ambition.md); ambition never overrides accessibility, performance, or usable content.

**Diverge before you commit.** Write down the obvious answer you would reach for (concept, fonts, palette, hero, section sequence), then deal three directions with `python3 "${CLAUDE_SKILL_DIR}/scripts/diverge.py"`, run from the project folder, and build the one it assigns. Do not pass `--seed`: the dealer picks the seed, refuses one you choose unless it repeats an earlier draw, and appends every draw to `deals.jsonl`. Override the assignment, whole or one axis, only with a written reason that names what in the brief it fails; preference is not a reason. Record every draw in that log, the assignment, and any override. Builds of the same brief converged on the same fonts, accent, and page structure, so this step is required, not optional. Follow [diverging from the defaults](references/divergence.md).

Avoid defaulting to:
- Generic SaaS landing-page structures.
- Unmotivated gradients and glow effects.
- Repetitive bento grids.
- Decorative blobs and generic AI imagery.
- Excessive cards, pills, borders, and shadows.
- Arbitrary oversized typography.
- Animation that delays or obscures information.

These patterns are not forbidden; use them only when they genuinely fit the project.

### 4. Plan the experience

Map the page or site structure before building.

- Prioritize the user's questions and tasks.
- Establish a clear hierarchy and logical content flow.
- Make the value proposition understandable quickly.
- Give each section a distinct purpose.
- Use visual variation without losing coherence.
- Keep calls to action clear and appropriately placed.
- Choose a composition for each section from the [composition patterns](references/composition.md); no two neighbouring sections share a pattern, and the page uses at least three.
- Specify normal, empty, loading, error, success, and form-validation states for key journeys; use actionable, truthful microcopy. See [content design](references/content-design.md).
- Preserve important existing routes, content, integrations, and user journeys in redesigns.

Do not add sections simply to make a page longer. Do not remove useful content merely to achieve minimalism.

### 5. Design and implement

Work directly in the existing codebase unless the user requests a separate prototype.

- Follow the project's framework, conventions, and package manager.
- Reuse and improve existing components where sensible.
- Create reusable components and design tokens for repeated patterns. Start from [`tokens.css`](references/templates/tokens.css) (fluid type, spacing, color roles with dark mode, and motion tokens) and replace its placeholder values with the brand's own.
- Use semantic HTML and accessible interaction patterns. Explicitly test keyboard navigation, visible focus, text/non-text contrast, accessible forms, and screen-reader behavior using [accessibility](references/accessibility.md).
- Use real project assets where available; do not invent testimonials, customer logos, statistics, awards, or product capabilities.
- Choose dependencies deliberately and avoid unnecessary packages.
- Ensure links, buttons, forms, menus, and other controls perform their intended actions.
- Keep responsive behavior intentional rather than merely shrinking desktop layouts.
- Optimize images, fonts, and loading behavior. Verify loading behavior and correct font shaping for every supported language, including RTL scripts.

Do not replace a working application with a static mockup. Do not claim an integration or interaction works unless it has been implemented and tested.

## Motion and scrolling standards

### Global smooth / eased scrolling

Smooth, eased scrolling is a default preference across website projects.

Aim for movement that feels fluid, controlled, and natural:
- Use smooth/eased scrolling where appropriate.
- Tune easing and duration so the page remains responsive to user input.
- Support mouse wheels, trackpads, keyboard navigation, and touch input.
- Keep anchor navigation smooth without causing confusing jumps.
- Avoid excessive smoothing, artificial lag, or a feeling that the page is detached from the user's input.
- Preserve expected browser behavior and avoid unnecessary scroll locking.
- Ensure the implementation works with sticky elements, dynamic content, and route changes.

Inspect the existing stack before choosing an implementation. A library such as Lenis may be appropriate, but it is not mandatory. Prefer native browser capabilities when they meet the design and accessibility requirements. Do not add a scrolling library just for its own sake.

Respect `prefers-reduced-motion`. Provide a reduced-motion experience and ensure core content and navigation remain available without animation.

### Optional section-specific scroll techniques

Before hand-writing an effect, check the [recipe library](references/recipes/README.md): split-text and image reveals, magnetic buttons, marquees, scroll-driven CSS, pinned sequences, view transitions, preloaders, horizontal scroll, shader backgrounds, and procedural textures. Each is browser-tested and ships with reduced-motion, mobile, and failure-mode handling. Use one only when it serves the brief's big idea or signature moment, and adapt its timing to the project's motion tokens.

Use these selectively when they improve storytelling or comprehension:

- **Pinned sections:** Hold a section or visual in place while its content changes.
- **Scroll-driven animation:** Tie animation progress to scroll position.
- **Sticky storytelling:** Keep a visual fixed while related text or data changes.
- **Parallax:** Create restrained depth through layered movement.
- **Horizontal sequences:** Map vertical scroll to horizontal content movement when it is intuitive.
- **Section transitions:** Connect scenes or sections with purposeful transitions.
- **Micro-interactions:** Provide responsive feedback for hover, focus, press, and state changes.

Do not confuse smooth scrolling with scroll hijacking.

Avoid taking control of the entire page's scroll behavior. Users must not feel trapped. Preserve intuitive scrolling, keyboard access, touch behavior, browser history, and the ability to reach content directly. If a pinned or scroll-controlled section is used, provide a sensible mobile and reduced-motion alternative.

### Motion quality

- Motion should communicate hierarchy, state, continuity, or brand personality.
- Use consistent timing and easing.
- Avoid animating every element.
- Avoid layout shifts and animation that blocks reading or interaction.
- Prefer transform and opacity for performant effects where suitable.
- Keep essential content visible and usable if animation fails or is disabled.

## Quality assurance

Do not finish after the first implementation.

When tools and environment permit:

1. Run the project using its existing scripts.
2. Inspect the rendered website in a browser.
3. Review all relevant pages and important states.
4. Test desktop, tablet, and mobile viewport sizes.
5. Test navigation, links, forms, menus, and calls to action.
6. Test smooth scrolling with mouse wheel, trackpad, touch, and keyboard.
7. Check pinned sections and scroll animations for trapping, jitter, or layout issues.
8. Check reduced-motion behavior.
9. Inspect console errors and failed network assets.
10. Refine spacing, typography, alignment, responsive layouts, and motion.

If browser inspection or a particular test is unavailable, say so rather than claiming it passed.

Measure before you judge: run `python3 "${CLAUDE_SKILL_DIR}/scripts/check_site.py" <site folder or dev-server URL> --out qa/site-check`, from the project folder (needs Playwright), to check overflow at 320, 768, and 1440, semantics, contrast, keyboard focus, content without JavaScript, reduced motion, links, and page structure (neighbouring sections with the same layout, more than one sticky split), and to save screenshots. Fix every failure and every structure warning, and re-run. Treat "could not be measured" as unknown, never as a pass.

Use the repeatable evaluation plan in [testing and QA](references/testing-and-qa.md). Changes to the skill itself are checked in its source repository with `python3 tools/check_skill.py`, which validates documentation contracts; this cannot replace functional or browser QA of a generated website.

## Definition of done

A project is ready when:

- Its design direction fits the actual brand and audience.
- The visual hierarchy and content flow are clear.
- The experience is coherent across pages and viewport sizes.
- Global smooth/eased scrolling feels polished without harming control.
- Optional motion techniques add value rather than friction.
- Existing essential functionality remains intact.
- Interactive elements work as intended.
- Accessibility and reduced-motion behavior have been considered.
- The implementation has been run and visually reviewed where possible.
- Known limitations are disclosed.

## Final response

Use the [final report template](references/templates/final-report.md). Summarize:
- What changed.
- The creative direction, ambition level, big idea, signature moment (if any), and key design decisions.
- Important motion and scrolling behavior.
- Pages or components updated.
- Tests actually performed.
- Any remaining issues or limitations.
- The reference-comparison table and which sources were actually inspected.
- Accessibility and interface-state tests actually performed, and any checks left unverified.

Do not claim award-worthiness, perfect quality, or successful testing without evidence.
