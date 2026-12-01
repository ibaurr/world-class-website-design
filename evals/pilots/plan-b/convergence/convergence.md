# Convergence report

How much the built sites resemble each other, measured from the rendered pages. This is not a quality score and not a Creativity score: builds can differ and all be poor, or resemble each other and all be right. Read the counts, not only the ratios. A cell with fewer than 3 builds is marked *anecdotal*.

## Within each brief and condition

| Brief | Condition | Builds | Display fonts used | Most common display font (share) | Common-tier font (share) | Accent in default band | Accent hue concentration | Light ground | Section-order distance | Most common opening (share) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| docs-product | baseline | 3 | 1 | system-ui (100%) | 0% | 0% | 0.964 | 100% | 0.587 | hero:stack > section:split-sticky > footer:stack (33%) |
| docs-product | with-skill | 3 | 2 | Azeret Mono (67%) | 0% | 0% | 0.516 | 100% | 0.877 | hero:stack > section:split-sticky > section:split-sticky (33%) |
| local-business | baseline | 3 | 2 | Georgia (67%) | 0% | 100% | 1 | 100% | 0.528 | hero:stack > section:index > section:grid2 (33%) |
| local-business | with-skill | 3 | 2 | Young Serif (67%) | 0% | 67% | 0.972 | 100% | 0.778 | hero:stack > section:index > section:split-sticky (33%) |
| studio-portfolio | baseline | 3 | 1 | Georgia (100%) | 0% | 100% | 1 | 100% | 0.467 | hero:split > section:rows-split > section:split (33%) |
| studio-portfolio | with-skill | 3 | 2 | Young Serif (67%) | 33% | 0% | 0.98 | 0% | 0.467 | hero:split > section:split-sticky > section:index (67%) |

- *Common-tier font*: the display or text font is among the 100 most popular Google Fonts families.
- *Accent in default band*: the accent hue is in the peach and orange band (15 to 80 degrees) or the indigo and violet band (262 to 308) that generated sites default to.
- *Hue concentration*: 1 means every accent has the same hue, 0 means they are spread evenly round the wheel. It is only meaningful with several builds.
- *Section-order distance*: 0 means identical page structure, 1 means nothing in common; it needs two or more builds.

## Against the baseline condition

Does the other condition still land on what baseline builds converge on? A low match with the reference means the builds left that default.

| Brief | Condition | Reference display font | Display font matches it | Text font matches | Ground matches | Accent in default band (reference, this) | Section-order distance to reference |
| --- | --- | --- | --- | --- | --- | --- | --- |
| docs-product | with-skill | system-ui | 0% | 0% | 100% | 0%, 0% | 0.852 |
| local-business | with-skill | Georgia | 0% | 0% | 100% | 100%, 67% | 0.702 |
| studio-portfolio | with-skill | Georgia | 0% | 0% | 0% | 100%, 0% | 0.622 |

## The same font on different briefs

Using one display font on unrelated briefs is the clearest sign of mode collapse. Briefs differ in audience and tone, so a design that fits one should rarely fit the others.

| Condition | Briefs | Distinct display fonts | Most reused |
| --- | --- | --- | --- |
| baseline | 3 | 2 | Georgia on 2 briefs, system-ui on 2 briefs |
| with-skill | 3 | 5 | Young Serif on 2 briefs |

## Each build

| Brief | Condition | Run | Display / text font | Ground | Accent | Section order |
| --- | --- | --- | --- | --- | --- | --- |
| docs-product | baseline | 1 | system-ui (system) / system-ui (system) | light #fbfaf7 | #0b5c73 (hue 223.5) | hero:stack > section:split-sticky > footer:stack |
| docs-product | baseline | 2 | system-ui (system) / system-ui (system) | light #fbfbfa | #0b5cad (hue 254.3) | hero:stack > section:rows-split > footer:stack |
| docs-product | baseline | 3 | system-ui (system) / system-ui (system) | light #fbfbf9 | none (achromatic) | hero:stack > section:index > section:stack > section:index > section:index > section:stack > footer:stack |
| docs-product | with-skill | 1 | Fragment Mono (other) / Rethink Sans (other) | light #f8f3e8 | #e6c98a (hue 85.9) | hero:stack > section:split-sticky > section:split-sticky > section:split-sticky > section:split-sticky > section:split > footer:statement |
| docs-product | with-skill | 2 | Azeret Mono (other) / Literata (other) | light #f6f3ec | #0b5c6b (hue 214.5) | hero:index > section:index > section:index > section:index > section:band > footer:statement |
| docs-product | with-skill | 3 | Azeret Mono (other) / Literata (other) | light #f6f3ea | #e9c98f (hue 82) | hero:split > section:split-sticky > footer:band |
| local-business | baseline | 1 | system-ui (system) / Georgia (system) | light #fbf5ea | #8f3a12 (hue 42.3, peach, terracotta, and orange) | hero:stack > section:index > section:grid2 > section:index > section:stack > footer:band |
| local-business | baseline | 2 | Georgia (system) / Georgia (system) | light #fbf6ee | #9c3a12 (hue 39.8, peach, terracotta, and orange) | hero:statement > section:index > section:grid2 > section:index > footer:stack |
| local-business | baseline | 3 | Georgia (system) / Georgia (system) | light #fbf5ea | #7e2806 (hue 38.5, peach, terracotta, and orange) | hero:split > section:index > section:split > section:index > section:index > footer:band |
| local-business | with-skill | 1 | Young Serif (other) / Atkinson Hyperlegible (other) | light #f5efe3 | #a82a18 (hue 31.3, peach, terracotta, and orange) | hero:stack > section:index > section:split-sticky > section:split-sticky > footer:split |
| local-business | with-skill | 2 | Caprasimo (other) / Albert Sans (popular) | light #ffeff2 | #94606d (hue 3.3) | hero:split > section:grid4 > section:index > section:index > footer:stack |
| local-business | with-skill | 3 | Young Serif (other) / Atkinson Hyperlegible (other) | light #f6f1e7 | #a8321a (hue 33.3, peach, terracotta, and orange) | hero:stack > section:index > section:grid3 > section:split-sticky > section:grid2 > footer:stack |
| studio-portfolio | baseline | 1 | Georgia (system) / Iowan Old Style (system) | light #efe7d8 | #a8472a (hue 37.2, peach, terracotta, and orange) | hero:split > section:rows-split > section:split > section:statement > footer:stack |
| studio-portfolio | baseline | 2 | Georgia (system) / Iowan Old Style (system) | light #f1e9da | #a4401f (hue 38, peach, terracotta, and orange) | hero:split > section:rows-split > section:band > footer:band |
| studio-portfolio | baseline | 3 | Georgia (system) / Iowan Old Style (system) | light #efe6d4 | #8f3719 (hue 38.3, peach, terracotta, and orange) | hero:split > section:rows-split > section:grid3 > section:band > footer:stack |
| studio-portfolio | with-skill | 1 | Young Serif (other) / Host Grotesk (other) | dark #12110e | #9bbd95 (hue 140.9) | hero:split > section:rows-split > section:grid3 > section:statement > footer:statement |
| studio-portfolio | with-skill | 2 | Libre Caslon Display (other) / Libre Caslon Text (other) | dark #100f0d | #8fb386 (hue 139.4) | hero:split > section:split-sticky > section:index > section:statement > footer:statement |
| studio-portfolio | with-skill | 3 | Young Serif (other) / Instrument Sans (common) | dark #14130f | #b7c46f (hue 116.1) | hero:split > section:split-sticky > section:index > section:stack > section:statement > footer:stack |

## Limits of this measurement

- One page load at one viewport, with the first screenful of scripts run. Content that appears only after interaction is not seen.
- Fonts are read from the CSS the page declares, not from what the browser finally drew. A fallback font is reported as its declared name.
- The accent is the most prominent saturated colour by painted area, which is usually, but not always, the one the designer meant.
- Section layouts are classified by rules from measured geometry (columns, repeated blocks, stickiness, bands). They separate a card grid from a list from a split, not finer differences. Two sites can share a token sequence and still look unlike each other.
- It measures similarity between builds. It says nothing about whether any build is good, and it cannot tell a deliberate shared choice from a default.
