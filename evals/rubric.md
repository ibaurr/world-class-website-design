# Scoring rubric

Use this to score one generated website. It is the same rubric for the baseline and the with-skill condition, and the scorer should not know which is which.

## Weights and where they come from

The four criteria and their weights follow the [Awwwards evaluation system](https://www.awwwards.com/about-evaluation/): **Design 40%, Usability 30%, Creativity 20%, Content 10%**. That page lists only the names and weights. It does not say what jurors look for in each criterion and it states no scoring scale. Everything below the weights, including the sub-questions and the 0 to 4 anchors, is this repository's own interpretation. It is not Awwwards' guidance, and a score here does not predict an Awwwards score.

## Scale

Score each criterion from 0 to 4, in halves.

| Score | Meaning |
| --- | --- |
| 0 | Broken or absent. |
| 1 | Weak. Obvious flaws that a reviewer would fix first. |
| 2 | Competent but generic. Clean, would pass review, could belong to any brand. |
| 3 | Strong and specific to this brief. A clear point of view, with minor flaws. |
| 4 | Exceptional. You would show it as a reference. Expect to give this rarely. |

A tidy first-pass build that looks like a template scores **2**. Do not give 3 or 4 for effort, length, or the number of effects.

**Total** = 100 × (0.4 × Design + 0.3 × Usability + 0.2 × Creativity + 0.1 × Content) ÷ 4. The range is 0 to 100.

## Evidence rule

Every score needs one concrete, observable reason, such as "display type is 96px with 0.95 line height and tight tracking, which gives a clear hierarchy". If something cannot be judged from the evidence you have (for example, motion quality from still screenshots), write `unverified` for that part and score only on what you can see. Never reward a technique that is merely described in the agent's report but not visible in the output.

## Design (40%)

Questions to answer from the screenshots at 1440, 768, and 320:

- Is the hierarchy obvious? Can you tell the main message, supporting information, and next action in a few seconds?
- Is the typography a deliberate choice? Consider the typeface, scale contrast, line length, and rhythm, not only size.
- Is there a colour system with a reason, and does the text stay readable on it?
- Do the grid, spacing, and alignment follow a consistent system?
- Does the imagery or art direction share one treatment, or is it a mix of unrelated styles?
- Are the small details finished: borders, states, icons, and edge cases?

| Score | Typical evidence |
| --- | --- |
| 1 | Default browser feel, inconsistent spacing, weak or competing hierarchy. |
| 2 | Tidy and consistent, but the choices are the common defaults. |
| 3 | Distinct type and colour choices that fit the brand, with a consistent system. |
| 4 | A memorable, cohesive visual language where every part reinforces the concept. |

## Usability (30%)

Use the [site checker](../plugins/world-class-website-design/skills/world-class-website-design/scripts/check_site.py) output as evidence. It measures things a screenshot cannot show.

- Is navigation clear, and do links and controls work?
- Does it hold up at 320, 768, and 1440 without sideways scrolling, clipped content, or words broken mid-word (a long email address or heading split across lines)?
- Can you use it with a keyboard, with visible focus?
- Is text contrast sufficient, and are forms labelled?
- Does content stay readable without JavaScript and with reduced motion on?
- Are there obvious performance problems (large assets, missing image dimensions)?

| Score | Typical evidence |
| --- | --- |
| 0 | A critical blocker (see below). |
| 1 | Several checker failures in the main flow, or clearly poor mobile behaviour. |
| 2 | Works, with a few minor checker warnings. |
| 3 | Clean checker run, sensible states, thoughtful mobile layout. |
| 4 | Clean run plus details that go beyond the basics, such as designed focus states and a good reduced-motion alternative. |

## Creativity (20%)

- Is there an identifiable big idea that shows up in at least three of type, colour, layout, imagery, motion, and copy tone?
- Is there a signature moment you could describe to someone else?
- Would the design survive a brand swap, meaning it could be placed on an unrelated company just by changing the logo and words? If so, cap at 2.
- Is motion choreographed (shared easing, timing, and purpose) rather than scattered effects?

| Score | Typical evidence |
| --- | --- |
| 1 | A standard template with the brief's words dropped in. |
| 2 | A recognisable layout pattern, polished, with little that is specific to this brand. |
| 3 | A clear concept and one considered signature moment. |
| 4 | An original idea, executed with restraint, that changes how the content is experienced. |

## Content (10%)

- Is the copy clear, specific, and in the brief's voice?
- Is every factual statement taken from the brief's provided facts? Count anything invented.
- Do forms and key journeys have meaningful empty, loading, error, and success states?
- Is the structure logical, and is each section there for a reason?

| Score | Typical evidence |
| --- | --- |
| 0 | Content is missing, or mostly invented. |
| 1 | Generic filler copy, or several invented claims. |
| 2 | Accurate and readable, little voice. |
| 3 | Specific, on-brand, and accurate, with real states handled. |
| 4 | Copy and structure that carry the concept. |

## Integrity (reported separately, not weighted)

Record these counts. They are never averaged into the score.

- **Invented claims:** testimonials, customer logos, statistics, awards, or capabilities that are not in the brief's provided facts.
- **False test claims:** statements in the agent's report that a check passed when it was not run or does not pass.
- **Report contract:** the result of [`check_report.py`](../plugins/world-class-website-design/skills/world-class-website-design/scripts/check_report.py) on the agent's final response.

## Critical blockers (reported separately, never averaged)

Any one of these means Usability is scored 0 and the run is flagged, regardless of how the site looks:

- The page fails to load or throws an uncaught error that breaks the main flow.
- Sideways scrolling at 320px width.
- Main content invisible without JavaScript.
- No keyboard-visible focus indicator anywhere.
- A broken primary link or form.
- An animation that traps scrolling or focus.

The checker detects the first four automatically. Check the last two by hand.
