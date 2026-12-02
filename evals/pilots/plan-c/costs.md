# Build costs

Model `claude-sonnet-5-5`, skill commit `643dd415937e`, cap $5.00 per run. Costs are what Claude Code reported (`total_cost_usd`), computed at API prices.

| Condition | Finished | Statuses | Total | Mean | Min | Max | Mean minutes | Denied commands |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| baseline | 9 of 9 | ok 9 | $1.57 | $0.17 | $0.13 | $0.25 | 1.3 | 0 |
| with-skill | 9 of 9 | ok 9 | $3.83 | $0.43 | $0.23 | $0.62 | 6.9 | 0 |

## Tokens

| Condition | Input | Output | Cache read | Cache write |
| --- | --- | --- | --- | --- |
| baseline | 100 | 95,992 | 1,220,515 | 122,071 |
| with-skill | 272 | 192,979 | 5,255,684 | 344,497 |

## Runs

| Brief | Condition | Run | Status | Cost | Minutes | Turns | Denied |
| --- | --- | --- | --- | --- | --- | --- | --- |
| docs-product | baseline | 1 | ok | $0.15 | 1.0 | 7 | 0 |
| docs-product | baseline | 2 | ok | $0.16 | 1.2 | 9 | 0 |
| docs-product | baseline | 3 | ok | $0.15 | 1.0 | 12 | 0 |
| docs-product | with-skill | 1 | ok | $0.30 | 4.1 | 13 | 0 |
| docs-product | with-skill | 2 | ok | $0.37 | 6.1 | 21 | 0 |
| docs-product | with-skill | 3 | ok | $0.23 | 3.7 | 13 | 0 |
| local-business | baseline | 1 | ok | $0.15 | 1.0 | 5 | 0 |
| local-business | baseline | 2 | ok | $0.13 | 1.0 | 5 | 0 |
| local-business | baseline | 3 | ok | $0.17 | 1.3 | 7 | 0 |
| local-business | with-skill | 1 | ok | $0.49 | 7.1 | 25 | 0 |
| local-business | with-skill | 2 | ok | $0.54 | 10.3 | 25 | 0 |
| local-business | with-skill | 3 | ok | $0.36 | 6.5 | 18 | 0 |
| studio-portfolio | baseline | 1 | ok | $0.21 | 1.7 | 8 | 0 |
| studio-portfolio | baseline | 2 | ok | $0.20 | 1.5 | 8 | 0 |
| studio-portfolio | baseline | 3 | ok | $0.25 | 2.1 | 14 | 0 |
| studio-portfolio | with-skill | 1 | ok | $0.62 | 7.7 | 27 | 0 |
| studio-portfolio | with-skill | 2 | ok | $0.45 | 8.4 | 21 | 0 |
| studio-portfolio | with-skill | 3 | ok | $0.48 | 8.0 | 26 | 0 |
