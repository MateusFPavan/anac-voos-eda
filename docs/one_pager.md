# Brazilian Aviation Delays Rose 58% in 2022 — Driven by Capacity, Not the Calendar

Analyzed 876,000 official flight records to test whether delay follows a
seasonal pattern — and found the real driver instead.

## Headline finding

**Mean flight delay rose 58% from January to December 2022** (3.9 → 6.2
minutes), tracking a 39% year-over-year surge in national air traffic (ANAC).
February and July — both conventional "high season" months — posted the
*lowest* delay figures of the year, ruling out the seasonal explanation most
analyses would default to.

## Why it matters

Airlines and regulators typically plan capacity around calendar-based high
season. If delay actually tracks demand growth instead, that planning
misdiagnoses the problem — resourcing the wrong months and missing the early
warning signs that show up as soon as February.

## What I did

- Sourced official 2022 flight data directly from Brazil's civil aviation
  regulator (ANAC) — not a pre-cleaned dataset — and integrated 12 monthly
  files into one analysis-ready table.
- Built a data-cleaning pipeline that caught and corrected a real scoping
  error inflating one airline's cancellation rate by 3x, and separated
  genuine data errors from legitimate extreme delays instead of treating all
  outliers the same way.
- Validated every cleaning decision against the raw data with a zero-residual
  before/after check, rather than assuming the pipeline was correct.
- Controlled for confounds (cargo vs. passenger traffic, flight duration)
  before drawing any cross-airline or cross-region comparison.

## Results

- Identified that a single punctuality ranking across airlines is misleading:
  the three most "delayed" carriers turned out to be cargo/charter operators
  with a fundamentally different operating model, not underperforming
  passenger airlines.
- Found that international flight delay is 2–3x more *variable* than
  domestic, not later on average — a distinction that changes how connection
  buffers should be planned.
- Explained regional cancellation disparity for one region via traffic
  composition, while flagging a second region's anomaly as a real, unresolved
  finding rather than overstating certainty.

## Skills

`Python` `pandas` `matplotlib/seaborn` `data cleaning & validation` `EDA`
`statistical reasoning` `technical writing`

## Links

- [Full README](../README.md) · [Technical report](../docs/technical_report.md)
- [Repository](https://github.com/MateusFPavan/anac-voos-eda)
