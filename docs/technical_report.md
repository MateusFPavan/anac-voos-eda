# Technical Report: Brazilian Civil Aviation EDA — ANAC VRA 2022

## 1. Executive Summary

This project analyzes 875,965 flight records from ANAC, Brazil's civil aviation
regulator, covering all of 2022, to answer four questions about delay and
cancellation: whether they follow a seasonal pattern, whether international
flights underperform domestic ones, whether a single punctuality ranking across
airlines is meaningful, and whether regional disparities are real. The headline
finding is that delay did not spike seasonally in 2022; it grew almost
continuously from February to December, tracking the month-over-month growth in
flight volume and consistent with the accelerated post-pandemic capacity
recovery that ANAC itself reported for that year. The practical recommendation
is that capacity planning — crew, maintenance, connection buffers — should scale
continuously against demand projections rather than in reactive blocks around
the traditional high season, and that early-quarter data, not November's, is
where the warning signs already appear.

## 2. Background & Problem Statement

Airlines, airports, and regulators routinely treat delay and cancellation as
seasonal problems, concentrating operational attention on the conventional
Brazilian high season — December through February, and July. That framing
carries a real planning cost: if the underlying driver of delay is not seasonal
but structural, resources allocated only around the calendar will consistently
arrive too late relative to where the strain actually builds. This project
tests that assumption directly against a full year of official flight data,
and, having found it does not hold, goes on to ask three related questions
about where delay and cancellation are and are not comparable across flights:
by route type (domestic versus international), by airline, and by region.

## 3. Data

The dataset is ANAC's VRA (Voo Regular Ativo) records for the twelve months of
2022, downloaded directly from ANAC's open-data portal rather than a
pre-processed third-party source. After integration and cleaning, it contains
875,965 flight-leg records; regional and business comparisons in this report
use the 865,203 records with at least one endpoint in Brazil (see Methodology).
The data is tabular and time-indexed, with a geographic dimension (origin and
destination airport, mapped to Brazilian region) and a route-type dimension
(domestic or international, passenger or cargo). Full field definitions,
provenance, and licensing terms are documented in `docs/DATA_CARD.md`; the
principal caveats are that the data covers a single, atypical year, and that
2.45% of completed flights are missing a scheduled arrival time in the source
records, which excludes them from delay calculations without affecting
cancellation-rate figures.

## 4. Methodology

The analysis proceeded in three stages: integration of twelve monthly source
files into one table, enrichment with airport-to-region mapping, and cleaning,
followed by the exploratory analysis itself. Three methodological choices
materially shaped the results and are stated here explicitly, since each
reflects an assumption a reader should be able to evaluate rather than take on
faith.

First, a small fraction of records — 1.23% of the integrated dataset — describe
flight legs with no endpoint in Brazil at all, such as a Doha–Luxembourg
segment reported by an international cargo carrier. These are assumed to be an
artifact of how ANAC registers multi-leg international rotations rather than
genuine Brazilian air traffic, an assumption supported by their cancellation
rate (36.80%) being an order of magnitude higher than the rest of the dataset
(3.46%). All regional and cross-airline comparisons in this report are scoped
to records with a Brazilian endpoint (`touches_brazil == True`); the excluded
records are retained in the dataset, not deleted, so this scoping choice is
auditable rather than a silent exclusion.

Second, extreme delay values were split into two categories rather than
treated uniformly as outliers: implausible records (for example, one flight
whose recorded timestamp carried the wrong year) were flagged separately from
delays that were unusually large but internally consistent. Delays above the
99.9th percentile were classified as extreme only after the implausible
records were removed from that percentile calculation, on the assumption that
including known-bad data in a threshold calculation would distort the
threshold itself. This assumption was checked directly: recomputing the
threshold on the cleaned distribution shifted it by five minutes relative to
the uncorrected version (921 to 916 minutes), which suggests the distortion
was real but small.

Third, three airlines with the most extreme delay and cancellation
figures — identified by cross-referencing their ICAO codes against public
airline registries — turned out to be ACMI cargo carriers and a regional
air-taxi operator rather than scheduled passenger airlines. Rather than assume
this reflects genuinely poor operational performance, the analysis treats
route-type and carrier-type segmentation (domestic/international,
passenger/cargo) as a required control before any cross-airline or
cross-region comparison, on the assumption that these operating models are not
comparable on the same punctuality scale. This is not a statistical model with
a held-out evaluation set — there is no prediction target in this project —
but each major finding below was checked against a naive baseline expectation
before being accepted, in place of the train/test validation a predictive
project would use.

## 5. Results

**Seasonality.** The naive expectation was that delay and cancellation would
peak during the conventional high season (December–February, July). Median and
mean arrival delay across all in-scope flights instead grew almost
monotonically from February to December, correlated with monthly flight volume
at r=0.90 (r=0.899 when restricted to the 95.15% of flights operated by
regular passenger carriers, ruling out cargo/charter traffic as the driver).
February and July, both high-season months, recorded some of the year's lowest
delay figures, directly contradicting the seasonal baseline. Cancellation
followed a separate pattern, peaking in January, June, and November — months
that do not align with the high-season definition either.

**Domestic versus international.** The naive expectation was that a similar
median delay between domestic and international flights (−4 and −3 minutes
respectively) would imply similar overall performance. The interquartile range
tells a different story: −11 to +5 minutes for domestic flights against −16 to
+13 minutes for international ones, a gap that persists after controlling for
scheduled flight duration — standard deviation runs 1.9 to 2.9 times higher for
international flights depending on duration bracket. The apparent cancellation
gap (4.04% international against 2.84% domestic) is concentrated in a small
number of carriers; the median cancellation rate across international carriers
individually is 2.67%, close to the domestic figure.

**Cross-airline ranking.** The naive expectation was that a single ranking of
airlines by median delay would be a fair comparison. The three highest-median
carriers, once identified, were an ACMI cargo carrier (Atlas Air, ICAO `GTI`),
another ACMI cargo carrier (Kalitta Air, `CKS`), and a regional air-taxi
operator (MAP Linhas Aéreas, `PAM`) — none directly comparable to a scheduled
passenger airline. This baseline check invalidates a single cross-airline
ranking as reported; a valid ranking requires segmentation by operating model.

**Regional disparity.** The naive expectation was that regional cancellation
differences reflect regional infrastructure quality. The North region's
cancellation rate (5.17%, the highest of any region) dropped to 3.10% once
cargo and charter traffic was excluded — 13.83% of North-region traffic is
cargo or charter, three to five times any other region, driven by the regional
carrier PAM — supporting the infrastructure baseline for that region. The
South region did not follow the same pattern: the equivalent exclusion moved
its cancellation rate by only 0.22 percentage points, from 3.40% to 3.18%,
after which it becomes the highest-cancellation region among regular carriers.
This result does not fit the composition-based explanation that accounts for
the North and is reported as an open finding rather than an explained one.

## 6. Interpretation & Business Impact

The seasonality finding has a direct capacity-planning implication: if delay
tracks demand growth rather than the calendar, provisioning crew, maintenance
windows, and connection buffers only around the traditional high season
under-invests in the months where strain is actually accumulating and
over-invests attention in months, like February and July in 2022, that turn
out not to need it. The cost of acting on the wrong signal here is not
symmetric — under-provisioning during a demand ramp compounds into worse
service as the fattening delay tail in this data suggests, while
over-provisioning in a quiet month is a comparatively cheap and reversible
inefficiency. The international-variability finding has a similar asymmetry
for anyone planning connections: sizing a buffer to the median delay
under-protects against a real, wider tail of outcomes, while sizing it to the
dispersion costs some idle time on the ground but avoids the more expensive
failure mode of a missed connection. The airline-ranking finding is a
governance recommendation more than an operational one: applying one
punctuality threshold across structurally different business models risks
both unfairly penalizing cargo/charter operators and failing to catch a
genuine problem within that segment, since it would be masked by the segment's
naturally wider baseline. The regional finding recommends inaction rather than
action: the South's unexplained cancellation rate is a case for a small,
targeted follow-up investigation, not a case for reallocating resources on the
strength of a single unexplained statistic.

## 7. Limitations

This analysis covers a single calendar year during an atypical post-pandemic
recovery period, so the delay-growth pattern should not be assumed to repeat in
a more stable year without checking. The volume-delay correlation, while
strong, rests on twelve monthly observations with both series trending upward
over the same period, which limits how much causal weight it can carry on its
own. Three specific patterns remain unexplained rather than resolved: the
January, June, and November cancellation spikes, and the South region's
cancellation rate among regular carriers. A cargo/charter breakdown by region
or international routing was considered and set aside this round, since only
three carriers account for the 41,921 flights involved — too few to support a
further breakdown with confidence.

## 8. Conclusion & Next Steps

The core conclusion is that 2022 was a year of demand outrunning capacity in
Brazilian aviation, and that this shows up clearly enough in delay and
cancellation patterns to change how those patterns should be read and acted
on. The next steps that follow directly from this report are: checking whether
the delay-growth pattern recurs in 2023–2024 data; a targeted investigation of
the South region's cancellation rate by carrier, airport, and month, testing
winter weather as one hypothesis; a direct comparison of Atlas Air and Kalitta
Air against peer ACMI cargo carriers rather than the passenger-industry
average; and an explanation for the January, June, and November cancellation
spikes, none of which this dataset resolves on its own.

## 9. Appendix & References

- Data source: ANAC — [Histórico de
  voos](https://www.gov.br/anac/pt-br/assuntos/dados-e-estatisticas/historico-de-voos)
  (VRA dataset, 2022 monthly files).
- Contextual reference: ANAC's 2022 Annual Air Transport Report, cited for the
  ~39% year-over-year traffic growth figure used in Section 5.
- Full data dictionary and provenance: `docs/DATA_CARD.md`.
- Full cleaning decision log: `docs/cleaning_decisions.md`.
- Narrated walkthrough notebook: `notebooks/04_narrative_walkthrough.ipynb`.
- Full technical investigation notebook: `notebooks/03_eda.ipynb`.

---

## Self-check against must-haves

- Executive summary — present (Section 1)
- Explicit problem statement — present (Section 2)
- Methodology with justified choices and stated assumptions — present (Section 4)
- Results with the exact statistic, data slice, and baseline comparison for each
  finding — present (Section 5)
- Plain-English interpretation — present (Section 6)
- Limitations — present (Section 7)
