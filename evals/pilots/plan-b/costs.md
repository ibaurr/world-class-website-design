# Build costs

Model `claude-sonnet-5-5`, skill commit `6b4660e01346`, cap $5.00 per run. Costs are what Claude Code reported (`total_cost_usd`), computed at API prices.

| Condition | Finished | Statuses | Total | Mean | Min | Max | Mean minutes | Denied commands |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| baseline | 9 of 9 | ok 9 | $1.53 | $0.17 | $0.12 | $0.24 | 1.2 | 0 |
| with-skill | 9 of 9 | ok 9 | $2.87 | $0.32 | $0.27 | $0.48 | 4.9 | 0 |

## Tokens

| Condition | Input | Output | Cache read | Cache write |
| --- | --- | --- | --- | --- |
| baseline | 86 | 95,931 | 1,013,200 | 116,228 |
| with-skill | 198 | 146,553 | 3,349,967 | 258,283 |

## Runs

| Brief | Condition | Run | Status | Cost | Minutes | Turns | Denied |
| --- | --- | --- | --- | --- | --- | --- | --- |
| docs-product | baseline | 1 | ok | $0.19 | 1.2 | 10 | 0 |
| docs-product | baseline | 2 | ok | $0.12 | 0.9 | 5 | 0 |
| docs-product | baseline | 3 | ok | $0.12 | 0.8 | 4 | 0 |
| docs-product | with-skill | 1 | ok | $0.33 | 4.8 | 18 | 0 |
| docs-product | with-skill | 2 | ok | $0.27 | 5.0 | 17 | 0 |
| docs-product | with-skill | 3 | ok | $0.27 | 5.9 | 21 | 0 |
| local-business | baseline | 1 | ok | $0.19 | 1.4 | 5 | 0 |
| local-business | baseline | 2 | ok | $0.15 | 1.1 | 4 | 0 |
| local-business | baseline | 3 | ok | $0.13 | 1.0 | 3 | 0 |
| local-business | with-skill | 1 | ok | $0.31 | 3.5 | 16 | 0 |
| local-business | with-skill | 2 | ok | $0.28 | 2.6 | 15 | 0 |
| local-business | with-skill | 3 | ok | $0.32 | 4.9 | 18 | 0 |
| studio-portfolio | baseline | 1 | ok | $0.19 | 1.3 | 8 | 0 |
| studio-portfolio | baseline | 2 | ok | $0.20 | 1.7 | 9 | 0 |
| studio-portfolio | baseline | 3 | ok | $0.24 | 1.8 | 10 | 0 |
| studio-portfolio | with-skill | 1 | ok | $0.31 | 4.9 | 17 | 0 |
| studio-portfolio | with-skill | 2 | ok | $0.48 | 8.4 | 26 | 0 |
| studio-portfolio | with-skill | 3 | ok | $0.31 | 4.6 | 17 | 0 |
