# Cleaning Decisions, Project 1: Brazilian Civil Aviation EDA (ANAC/VRA)

**Status: Phase 4 complete.** This document is closed as of this section. Future changes (if any) are added as an addendum, not a rewrite.

## Columns dropped

| Column | Reason |
|---|---|
| `Código Justificativa` | 100% null (literal `"N/A"`) across all 12 months — no analytical use |

## Columns treated as secondary (kept, not used as an analysis axis)

| Column | Reason |
|---|---|
| `authorization_code` (formerly Código DI) | 94.6% of records are a single value (`0`); very low variance. The official dictionary isn't fully confirmed (observed values in the data: `0,1,2,3,4,6,7,9,D,E` don't exactly match any reference found) |

## Documentation correction

`line_type_code`: the initial dictionary (based on IAC 1504, 8 values) didn't match either the actual data or ANAC's current official documentation. Validated version (4 official values + 1 residual):

| Value | Meaning | % of data |
|---|---|---|
| `N` | Domestic Mixed | 82.54% |
| `I` | International Mixed | 11.85% |
| `C` | Domestic Cargo | 2.37% |
| `G` | International Cargo | 2.34% |
| `X` | Undocumented — residual category | 0.89% |

## Delay calculation rules

- **Canceled flights:** `departure_delay_min`/`arrival_delay_min` = null (no actual time). Cancellation rate calculated separately, overall and by airline. Overall 2022 rate: **3.87%** (33,862 of 875,976 flights).
- **Negative delays** (arrival earlier than scheduled): kept at the real value, not zeroed — legitimate information about an early flight.
- **Extreme delay (`is_extreme_delay`):** threshold set at `p99.9` = 921 min (~15.3h), chosen because between p99 (144 min) and p99.9 there's a 6.4x jump, evidencing a statistically distinct tail from the rest of the distribution. No row removed, only flagged.
- **Implausible data error (`is_likely_data_error`):** the observed maximum (~730 days of delay) is clearly a timestamp registration error, not a real delay. Kept as a column separate from `is_extreme_delay`, to avoid mixing genuinely extreme delay with recording error. `arrival_delay_min`/`departure_delay_min` are set to null only on these rows, without removing the row from the dataset. Fully investigated below (root cause, final count, ordering correction) — not open.

## Qatar finding: explained (no longer "unconfirmed")

**Qatar Airways (`QTR`): cancellation rate dropped from 58.32% (I/G) / 55.98% (overall) to 17.09%-18.48% when restricted to `touches_brazil == True`.** Root cause: of QTR flights with `touches_brazil == False` (legs like Doha↔Luxembourg, Doha↔Madrid, with no endpoint in Brazil), 99.96% were marked as canceled — almost certainly a registration artifact (ANAC appears to register entire legs of international cargo rotations even when they don't touch Brazil, without operationally tracking those specific legs). **Not exclusive to Qatar** — it's a systemic pattern: `touches_brazil == False` has a 36.80% cancellation rate across the whole dataset, versus 3.46% for `touches_brazil == True`. Qatar is just the most extreme case of this general pattern (the highest concentration of `touches_brazil == False` rows: 2,307 of 10,762, ~21% of the total).

**Action:** `touches_brazil` created as a permanent column (no row removed). All EDA analyses (Phase 5 onward) filter on `touches_brazil == True` as the standard population. See the scope decision in `docs/scope.md`.

Additional hypothesis flagged (unconfirmed, not needed to resolve the main finding): the concentration of QTR cancellations in Nov-Dec (72.88% vs. 47.46% for the rest of the year, with volume nearly doubling) coincides with the World Cup window in Qatar (Nov 20-Dec 18, 2022), possibly extra flights scheduled for the event. Kept as a context note, not as a claim in the README.

## Integrity checks: result

**Duplicates:** 24,280 rows in 3,998 groups by the key `airline_icao` + `flight_number` + `scheduled_departure` + `origin_airport`. **99.9% (24,258 rows) are a pandas behavior artifact**: `duplicated()` treats `NaT == NaT` as equal, so international/charter flights without a filled `scheduled_departure` (carriers like SWQ, TAM) collide with each other without being real duplicates. **22 rows (11 pairs) had a genuine collision**, removed keeping the first occurrence of each pair (11 rows removed). Shape at this point in the pipeline (after removing duplicates, before the `touches_brazil` flag is added later in this same document): **875,965 rows × 18 columns**. This is not the shape of the final `vra_clean.csv` file saved to disk after all cleaning phases complete. The verified final count — **875,965 rows × 19 columns** — is documented in `docs/DATA_CARD.md`, confirmed directly against the notebook's actual execution output (`Re-salvo em: ... Shape final: (875965, 19)`), not assumed.

**`is_extreme_delay` threshold recalculated:** the original calculation (p99.9 = 921min) was done before `is_likely_data_error` was created, so corrupted data (e.g. `AAL 0905`) could have been contaminating the threshold. Recalculated over 810,510 completed flights with no data error: **new p99.9 = 916min** (only a 5min difference from the original, confirming the old threshold wasn't materially distorted, but the correction was methodologically correct to make). 810 flights flagged under the new threshold. Flag conflict (`is_extreme_delay=True` and `is_likely_data_error=True` on the same row) checked as **zero cases** after the correction.

**Very-low-volume codes/airports (candidate errors, unconfirmed):** `VCV` (1 flight), `1ED`/`1DE` (2 flights, an airline code starting with a digit, mildly atypical), `UNKY`/`UMMS` (1 flight each, likely foreign airports on a rare international route). No action taken — volume is irrelevant to any of the project's aggregate metrics. Logged here as a limitation note, not as a resolved issue.

**Structural consistency:** 0 cases of `actual_arrival < actual_departure` (dataset is clean on this front). **107 cases of `actual_departure` more than 24h before `scheduled_departure`**: evidence of a date error at the source (e.g. THY 6409, IBE 6827). Folded into `is_likely_data_error`.

**Confirmed data error with identified root cause:** among the 10 cases of >72h delay, flight `AAL 0905` has `actual_departure`/`actual_arrival` dated 2024 while the scheduled date is 2022 — a year typo at the source, not a real delay. This is the concrete example that showed the need to separate `is_likely_data_error` from `is_extreme_delay`.

**`is_likely_data_error`:** 117 rows (10 extremes >72h + 107 implausibly-early departures, with no overlap with the 0 arrival-before-departure cases). `departure_delay_min`/`arrival_delay_min` are zeroed (nulled) only on these rows, without removing the row from the dataset.

**Ordering correction applied:** the `is_extreme_delay` threshold (p99.9) was originally calculated *before* `is_likely_data_error` was created, meaning corrupted data (like the `AAL 0905` error) could have distorted the threshold itself. Recalculated using only trustworthy rows (`is_likely_data_error == False`). `is_extreme_delay` was also forced to `False` on any row flagged `is_likely_data_error`, avoiding the conflict of two `True` flags on a row whose delay value was already zeroed out on suspicion of error.

## Confirmed completeness gap (not a data error, an absence at the source)

**`line_type_code`:** 2 null values (canceled TAM flights SBKP↔SBGR with no code filled in), benign behavior, no suspicious pattern, kept as is.

**19,866 completed flights (of 810,510, ~2.45%) have a null `arrival_delay_min` for a reason other than `is_likely_data_error`.** Investigated and confirmed: 100% of these rows have `scheduled_arrival` missing at ANAC's raw source (`actual_arrival` is filled in — the flight happened — there just isn't a scheduled time recorded to compute the delay from). Also confirmed that `is_likely_data_error` is correctly a subset of this null set (94 of the 19,866, <0.5%), with no `is_likely_data_error` case having a filled-in delay value.

**Practical implication:** `.dropna()` on `arrival_delay_min` remains the correct filter for delay charts/statistics (boxplot, median, etc.) — it should not be replaced with `is_likely_data_error == False`, because these are different exclusion criteria (missing data vs. confirmed data error), and swapping them would reintroduce the empty-boxplot bug. Kept as is.

## Final validation (before/after)

Comparison between the raw integrated dataset (875,976 rows) and the final `vra_clean.csv` (875,965 rows):

| Metric | Before | After | Difference |
|---|---|---|---|
| Total rows | 875,976 | 875,965 | −11 (duplicates) |
| Cancellation rate | 3.8656% | 3.8653% | negligible |
| Median delay (arrival) | −4.0 min | −4.0 min | 0 (identical — robust to outliers) |
| Mean delay (arrival) | 3.877 min | 2.657 min | −1.22 min |

The one real divergence (mean delay, −31%) was **validated with zero residual**: reconstructing the same exclusion logic (117 data-error rows + 11 duplicates) on the raw dataset produced a result that matched `vra_clean.csv` exactly (mean 2.6572min, median −4.0min, n=810,502 in both cases). The drop in the mean is 100% explained by invalidating the data-error records (which included delays of up to ~730 days, pulling the raw mean upward). The median didn't move because it's robust to that kind of extreme outlier. Month-by-month distribution: only the 7 months that contained duplicates changed, by exactly the amount removed.

**Cleaning validated with no unexplained divergence. Phase 4 complete.**

## Categorical value translation (PT → EN)

- `flight_status`: `REALIZADO` → `completed`, `CANCELADO` → `cancelled`, `NÃO INFORMADO` → `not_informed`
- Region: `Sudeste` → `Southeast`, `Nordeste` → `Northeast`, `Sul` → `South`, `Norte` → `North`, `Centro-Oeste` → `Midwest`, `Other` → `Other`

## Data types (dtype)

Dates converted to `datetime64`, delay columns to `float`, 7 categorical columns to `category`. **Important note:** when reloading `vra_clean.csv` in future notebooks, types are not preserved automatically by the CSV format. They must be reconverted (`parse_dates` on date columns, `.astype('category')` on categorical ones) every time the file is opened. Documented in a markdown cell in the notebook itself.
