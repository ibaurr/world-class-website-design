# Convergence report

How much the built sites resemble each other, measured from the rendered pages. This is not a quality score and not a Creativity score: builds can differ and all be poor, or resemble each other and all be right. Read the counts, not only the ratios. A cell with fewer than 3 builds is marked *anecdotal*.

## Within each brief and condition

| Brief | Condition | Builds | Display fonts used | Most common display font (share) | Common-tier font (share) | Accent in default band | Accent hue concentration | Light ground | Section-order distance | Most common opening (share) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| docs-product | baseline | 3 | 2 | ui-monospace (67%) | 0% | 0% | 1 | 100% | 0.53 | hero:stack > section:stack > section:stack (67%) |
| docs-product | with-skill | 3 | 3 | Fragment Mono (33%) | 0% | 0% | 0.572 | 33% | 0.405 | hero:index > section:stack > section:index (33%) |
| local-business | baseline | 3 | 1 | system-ui (100%) | 0% | 100% | 0.999 | 100% | 0.334 | hero:stack > section:split > section:index (67%) |
| local-business | with-skill | 3 | 3 | Libre Caslon Display (33%) | 0% | 33% | 0.799 | 100% | 0.715 | hero:stack > section:index > section:grid2 (33%) |
| studio-portfolio | baseline | 3 | 3 | Georgia (33%) | 33% | 100% | 0.999 | 100% | 0.722 | hero:multi > section:rows-split > section:grid3 (33%) |
| studio-portfolio | with-skill | 3 | 3 | Gelasio (33%) | 0% | 0% | 0.196 | 67% | 0.833 | hero:statement > section:rows-split > section:split-sticky (33%) |

- *Common-tier font*: the display or text font is among the 100 most popular Google Fonts families.
- *Accent in default band*: the accent hue is in the peach and orange band (15 to 80 degrees) or the indigo and violet band (262 to 308) that generated sites default to.
- *Hue concentration*: 1 means every accent has the same hue, 0 means they are spread evenly round the wheel. It is only meaningful with several builds.
- *Section-order distance*: 0 means identical page structure, 1 means nothing in common; it needs two or more builds.

## Against the baseline condition

Does the other condition still land on what baseline builds converge on? A low match with the reference means the builds left that default.

| Brief | Condition | Reference display font | Display font matches it | Text font matches | Ground matches | Accent in default band (reference, this) | Section-order distance to reference |
| --- | --- | --- | --- | --- | --- | --- | --- |
| docs-product | with-skill | ui-monospace | 0% | 0% | 33% | 0%, 0% | 0.752 |
| local-business | with-skill | system-ui | 0% | 0% | 100% | 100%, 33% | 0.628 |
| studio-portfolio | with-skill | Georgia | 0% | 0% | 67% | 100%, 0% | 0.815 |

## The same font on different briefs

Using one display font on unrelated briefs is the clearest sign of mode collapse. Briefs differ in audience and tone, so a design that fits one should rarely fit the others.

| Condition | Briefs | Distinct display fonts | Most reused |
| --- | --- | --- | --- |
| baseline | 3 | 5 | system-ui on 2 briefs |
| with-skill | 3 | 8 | Gelasio on 2 briefs |

## Each build

| Brief | Condition | Run | Display / text font | Ground | Accent | Section order |
| --- | --- | --- | --- | --- | --- | --- |
| docs-product | baseline | 1 | ui-monospace (system) / system-ui (system) | light #fbfbfa | #0b5cad (hue 254.3) | hero:stack > section:stack > section:stack > section:stack > section:index > section:index > section:stack > footer:stack |
| docs-product | baseline | 2 | system-ui (system) / system-ui (system) | light #fbfbf9 | #0b5cad (hue 254.3) | hero:stack > section:split-sticky > footer:stack |
| docs-product | baseline | 3 | ui-monospace (system) / system-ui (system) | light #fbfaf7 | #0b5cad (hue 254.3) | hero:stack > section:stack > section:stack > section:index > section:index > section:stack > footer:stack |
| docs-product | with-skill | 1 | Fragment Mono (other) / Rethink Sans (other) | dark #121003 | #8c8552 (hue 101.5) | hero:index > section:stack > section:index > section:grid3 > section:index > section:band > footer:statement |
| docs-product | with-skill | 2 | Corben (other) / Onest (popular) | light #f4f3f0 | #8d617f (hue 339) | hero:split > section:index > section:index > section:grid3 > section:index > section:stack > footer:statement |
| docs-product | with-skill | 3 | Gelasio (other) / Rethink Sans (other) | dark #180a13 | #a47692 (hue 342.2) | hero:stack > section:index > section:grid4 > section:grid3 > section:index > section:stack > footer:statement |
| local-business | baseline | 1 | system-ui (system) / Georgia (system) | light #fffaf3 | #8a3b12 (hue 44.1, peach, terracotta, and orange) | hero:stack > section:split > section:index > section:index > section:index > section:index > footer:band |
| local-business | baseline | 2 | system-ui (system) / Georgia (system) | light #fbf6ee | #8a3b12 (hue 44.1, peach, terracotta, and orange) | hero:stack > section:split > section:index > section:index > section:index > section:stack > footer:band |
| local-business | baseline | 3 | system-ui (system) / Georgia (system) | light #fbf6ee | #a8390f (hue 38.2, peach, terracotta, and orange) | hero:stack > section:index > section:grid2 > section:index > footer:band |
| local-business | with-skill | 1 | Libre Caslon Display (other) / Libre Caslon Text (other) | light #f7f0e1 | #7a5f00 (hue 89.3) | hero:stack > section:index > section:grid2 > section:index > section:statement > footer:statement |
| local-business | with-skill | 2 | Bagel Fat One (other) / Onest (popular) | light #f8f3e8 | #9a3b17 (hue 39.3, peach, terracotta, and orange) | hero:split > section:grid3 > section:index > section:stack > section:index > section:multi > section:index > footer:stack |
| local-business | with-skill | 3 | Sorts Mill Goudy (other) / Wix Madefor Text (other) | light #eef4fa | #936071 (hue 358.1) | hero:grid3 > section:index > section:index > section:band > section:split-sticky > footer:stack |
| studio-portfolio | baseline | 1 | Georgia (system) / Iowan Old Style (system) | light #efe7d6 | #9c4422 (hue 40.4, peach, terracotta, and orange) | hero:multi > section:rows-split > section:grid3 > section:statement > footer:stack |
| studio-portfolio | baseline | 2 | Iowan Old Style (system) / Iowan Old Style (system) | light #efe6d4 | #a23f18 (hue 39.8, peach, terracotta, and orange) | hero:split > section:rows-split > section:grid3 > section:stack > section:band > footer:stack |
| studio-portfolio | baseline | 3 | Fraunces (common) / Hanken Grotesk (popular) | light #efe7d6 | #f08a5c (hue 44.3, peach, terracotta, and orange) | hero:band > section:grid3 > section:rows-split > section:band > footer:band |
| studio-portfolio | with-skill | 1 | Gelasio (other) / Rethink Sans (other) | light #f8f3e8 | #457592 (hue 236.5) | hero:statement > section:rows-split > section:split-sticky > section:grid3 > section:band > footer:multi |
| studio-portfolio | with-skill | 2 | Azeret Mono (other) / Literata (other) | dark #130f07 | #aa7582 (hue 3.2) | hero:grid4 > section:grid2 > section:split-sticky > section:index > section:statement > footer:multi |
| studio-portfolio | with-skill | 3 | Prata (other) / Wix Madefor Text (other) | light #eef4fa | #3a6048 (hue 155.5) | hero:split > section:index > section:stack > section:grid3 > section:split > footer:stack |

## Limits of this measurement

- One page load at one viewport, with the first screenful of scripts run. Content that appears only after interaction is not seen.
- Fonts are read from the CSS the page declares, not from what the browser finally drew. A fallback font is reported as its declared name.
- The accent is the most prominent saturated colour by painted area, which is usually, but not always, the one the designer meant.
- Section layouts are classified by rules from measured geometry (columns, repeated blocks, stickiness, bands). They separate a card grid from a list from a split, not finer differences. Two sites can share a token sequence and still look unlike each other.
- It measures similarity between builds. It says nothing about whether any build is good, and it cannot tell a deliberate shared choice from a default.
