# Convergence report

How much the built sites resemble each other, measured from the rendered pages. This is not a quality score and not a Creativity score: builds can differ and all be poor, or resemble each other and all be right. Read the counts, not only the ratios. A cell with fewer than 3 builds is marked *anecdotal*.

## Within each brief and condition

| Brief | Condition | Builds | Display fonts used | Most common display font (share) | Common-tier font (share) | Accent in default band | Accent hue concentration | Light ground | Section-order distance | Most common opening (share) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| docs-product | baseline | 3 | 2 | ui-monospace (67%) | 0% | 0% | 0.979 | 100% | 0.429 | hero:stack > section:stack > section:stack (67%) |
| docs-product | with-skill | 3 | 2 | Iowan Old Style (67%) | 0% | 33% | 0.278 | 100% | 0.5 | hero:stack > section:index > section:split-sticky (67%) |
| local-business | baseline | 3 | 2 | system-ui (67%) | 0% | 100% | 1 | 100% | 0.5 | hero:multi > section:index > section:index (33%) |
| local-business | with-skill | 3 | 3 | Young Serif (33%) | 0% | 100% | 0.989 | 100% | 0.556 | hero:grid3 > section:index > section:index (33%) |
| studio-portfolio | baseline | 3 | 2 | Georgia (67%) | 0% | 67% | 0.788 | 67% | 0.478 | hero:split > section:rows-split > section:grid3 (67%) |
| studio-portfolio | with-skill | 3 | 2 | Besley (67%) | 33% | 0% | 0.901 | 33% | 0.756 | hero:band > section:rows-split > section:split-sticky (33%) |

- *Common-tier font*: the display or text font is among the 100 most popular Google Fonts families.
- *Accent in default band*: the accent hue is in the peach and orange band (15 to 80 degrees) or the indigo and violet band (262 to 308) that generated sites default to.
- *Hue concentration*: 1 means every accent has the same hue, 0 means they are spread evenly round the wheel. It is only meaningful with several builds.
- *Section-order distance*: 0 means identical page structure, 1 means nothing in common; it needs two or more builds.

## Against the baseline condition

Does the other condition still land on what baseline builds converge on? A low match with the reference means the builds left that default.

| Brief | Condition | Reference display font | Display font matches it | Text font matches | Ground matches | Accent in default band (reference, this) | Section-order distance to reference |
| --- | --- | --- | --- | --- | --- | --- | --- |
| docs-product | with-skill | ui-monospace | 0% | 67% | 100% | 0%, 33% | 0.782 |
| local-business | with-skill | system-ui | 0% | 0% | 100% | 100%, 100% | 0.656 |
| studio-portfolio | with-skill | Georgia | 0% | 0% | 33% | 67%, 0% | 0.72 |

## The same font on different briefs

Using one display font on unrelated briefs is the clearest sign of mode collapse. Briefs differ in audience and tone, so a design that fits one should rarely fit the others.

| Condition | Briefs | Distinct display fonts | Most reused |
| --- | --- | --- | --- |
| baseline | 3 | 4 | Georgia on 2 briefs, system-ui on 2 briefs |
| with-skill | 3 | 6 | Besley on 2 briefs |

## Each build

| Brief | Condition | Run | Display / text font | Ground | Accent | Section order |
| --- | --- | --- | --- | --- | --- | --- |
| docs-product | baseline | 1 | ui-monospace (system) / system-ui (system) | light #fbfbf9 | #0b5a8a (hue 243.2) | hero:stack > section:stack > section:stack > section:index > section:index > section:index > section:stack > footer:stack |
| docs-product | baseline | 2 | system-ui (system) / system-ui (system) | light #fbfaf7 | #0b5c6b (hue 214.5) | section:stack > section:stack > section:stack > section:stack > section:stack > section:stack > section:stack > section:stack > section:stack > section:index > section:stack > section:stack > section:index > section:stack |
| docs-product | baseline | 3 | ui-monospace (system) / system-ui (system) | light #fbfbf9 | #0b5c75 (hue 225.5) | hero:stack > section:stack > section:stack > section:index > section:index > section:index > section:stack > footer:stack |
| docs-product | with-skill | 1 | Iowan Old Style (system) / system-ui (system) | light #f6f3ec | #e8c987 (hue 85.4) | hero:multi > section:index > section:split-sticky > section:split > section:index > footer:split |
| docs-product | with-skill | 2 | Iowan Old Style (system) / system-ui (system) | light #f5f3ee | #b93d0b (hue 38.2, peach, terracotta, and orange) | hero:stack > section:index > section:split-sticky > section:stack > section:index > section:split > footer:statement |
| docs-product | with-skill | 3 | Fragment Mono (other) / Rethink Sans (other) | light #f8f3e8 | #0074b6 (hue 244.4) | hero:stack > section:index > section:split-sticky > section:grid3 > section:index > section:band > footer:stack |
| local-business | baseline | 1 | system-ui (system) / Georgia (system) | light #fbf6ee | #7c2a0e (hue 37.8, peach, terracotta, and orange) | hero:multi > section:index > section:index > section:index > section:stack > footer:band |
| local-business | baseline | 2 | Georgia (system) / system-ui (system) | light #fbf5ec | #9a3412 (hue 37.3, peach, terracotta, and orange) | hero:stack > section:index > section:grid2 > section:index > footer:band |
| local-business | baseline | 3 | system-ui (system) / Georgia (system) | light #fffaf2 | #8a3412 (hue 39.8, peach, terracotta, and orange) | hero:stack > section:index > section:index > section:index > section:index > footer:stack |
| local-business | with-skill | 1 | Young Serif (other) / Atkinson Hyperlegible Next (other) | light #f1f3ef | #ff9a5c (hue 50.8, peach, terracotta, and orange) | hero:grid3 > section:index > section:index > section:split-sticky > section:grid3 > footer:band |
| local-business | with-skill | 2 | Besley (other) / Geologica (other) | light #f3efe6 | #a3301a (hue 32.9, peach, terracotta, and orange) | hero:index > section:split-sticky > section:index > section:split-sticky > section:band > footer:band |
| local-business | with-skill | 3 | Caprasimo (other) / Albert Sans (popular) | light #f6efe2 | #a42f17 (hue 33.3, peach, terracotta, and orange) | hero:statement > section:index > section:grid2 > section:split-sticky > footer:band |
| studio-portfolio | baseline | 1 | Georgia (system) / Iowan Old Style (system) | light #efe7d6 | #9c4421 (hue 40.8, peach, terracotta, and orange) | hero:statement > section:rows-split > section:band > section:statement > footer:stack |
| studio-portfolio | baseline | 2 | Iowan Old Style (system) / Iowan Old Style (system) | light #efe8da | #34432a (hue 133.4) | hero:split > section:rows-split > section:grid3 > section:stack > footer:stack |
| studio-portfolio | baseline | 3 | Georgia (system) / Iowan Old Style (system) | dark #1b1612 | #e0a44f (hue 73.4, peach, terracotta, and orange) | hero:split > section:rows-split > section:grid3 > section:stack > section:stack > footer:stack |
| studio-portfolio | with-skill | 1 | Besley (other) / Geologica (other) | light #ebe4d3 | #c5d27c (hue 115.9) | hero:band > section:rows-split > section:split-sticky > section:band > footer:band |
| studio-portfolio | with-skill | 2 | Fanwood Text (other) / Schibsted Grotesk (common) | dark #130f07 | #7fa886 (hue 149.5) | hero:split > section:rows-split > section:grid3 > section:band > footer:statement |
| studio-portfolio | with-skill | 3 | Besley (other) / Geologica (other) | dark #14110d | #d9c9a6 (hue 86.3) | hero:split > section:index > section:multi > section:multi > section:grid3 > section:index > section:grid3 > section:statement > footer:statement |

## Limits of this measurement

- One page load at one viewport, with the first screenful of scripts run. Content that appears only after interaction is not seen.
- Fonts are read from the CSS the page declares, not from what the browser finally drew. A fallback font is reported as its declared name.
- The accent is the most prominent saturated colour by painted area, which is usually, but not always, the one the designer meant.
- Section layouts are classified by rules from measured geometry (columns, repeated blocks, stickiness, bands). They separate a card grid from a list from a split, not finer differences. Two sites can share a token sequence and still look unlike each other.
- It measures similarity between builds. It says nothing about whether any build is good, and it cannot tell a deliberate shared choice from a default.
