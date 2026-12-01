# Build costs

Model `claude-sonnet-5-5`, skill commit `5f8854d5a3ed`, cap $5.00 per run. Costs are what Claude Code reported (`total_cost_usd`), computed at API prices.

| Condition | Finished | Statuses | Total | Mean | Min | Max | Mean minutes | Denied commands |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| baseline | 9 of 9 | ok 9 | $1.48 | $0.16 | $0.13 | $0.21 | 1.2 | 0 |
| with-skill | 9 of 9 | ok 9 | $3.24 | $0.36 | $0.25 | $0.60 | 5.3 | 0 |

## Tokens

| Condition | Input | Output | Cache read | Cache write |
| --- | --- | --- | --- | --- |
| baseline | 84 | 90,015 | 987,905 | 119,517 |
| with-skill | 214 | 166,376 | 3,905,431 | 295,727 |

## Runs

| Brief | Condition | Run | Status | Cost | Minutes | Turns | Denied |
| --- | --- | --- | --- | --- | --- | --- | --- |
| docs-product | baseline | 1 | ok | $0.13 | 0.9 | 5 | 0 |
| docs-product | baseline | 2 | ok | $0.15 | 1.6 | 8 | 0 |
| docs-product | baseline | 3 | ok | $0.15 | 1.0 | 8 | 0 |
| docs-product | with-skill | 1 | ok | $0.29 | 3.8 | 13 | 0 |
| docs-product | with-skill | 2 | ok | $0.25 | 4.8 | 16 | 0 |
| docs-product | with-skill | 3 | ok | $0.28 | 3.5 | 16 | 0 |
| local-business | baseline | 1 | ok | $0.16 | 1.1 | 5 | 0 |
| local-business | baseline | 2 | ok | $0.15 | 1.2 | 6 | 0 |
| local-business | baseline | 3 | ok | $0.13 | 1.0 | 4 | 0 |
| local-business | with-skill | 1 | ok | $0.34 | 3.9 | 12 | 0 |
| local-business | with-skill | 2 | ok | $0.29 | 4.4 | 15 | 0 |
| local-business | with-skill | 3 | ok | $0.28 | 3.3 | 15 | 0 |
| studio-portfolio | baseline | 1 | ok | $0.19 | 1.3 | 8 | 0 |
| studio-portfolio | baseline | 2 | ok | $0.21 | 1.5 | 7 | 0 |
| studio-portfolio | baseline | 3 | ok | $0.19 | 1.5 | 8 | 0 |
| studio-portfolio | with-skill | 1 | ok | $0.60 | 8.4 | 30 | 0 |
| studio-portfolio | with-skill | 2 | ok | $0.42 | 7.2 | 20 | 0 |
| studio-portfolio | with-skill | 3 | ok | $0.50 | 8.1 | 25 | 0 |
