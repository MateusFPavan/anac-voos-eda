# Data Card: VRA (Voo Regular Ativo), ANAC, 2022

## Summary

Flight data for airlines operating in Brazil, for the full closed year 2022 (Jan-Dec), published by ANAC (Brazil's National Civil Aviation Agency) on its open-data portal. Each row is one flight leg (a single segment, not a full trip), with scheduled and actual departure/arrival times, status (completed/canceled/not reported), and airline, airport, and line-type identifiers.

## Source and license

- **Source**: [VRA: Voo Regular Ativo](https://www.gov.br/anac/pt-br/acesso-a-informacao/dados-abertos/areas-de-atuacao/voos-e-operacoes-aereas/voo-regular-ativo-vra), ANAC's (Brazilian federal government agency) open-data portal.
- **Raw files**: `VRA_2022{1..12}.csv`, downloaded directly from the portal, one per month.
- **Raw data license**: Brazilian government public data, made available under the Access to Information Law (LAI, Law 12,527/2011). ANAC does not attach an explicit license (e.g. Creative Commons) to the dataset. Used here for analytical/educational purposes, with attribution to the source.
- **This repository's license (code, notebooks, documentation)**: MIT — see [`LICENSE`](../LICENSE) at the project root. The code license does not extend to ANAC's raw data, which remains under the source agency's own terms.
- The raw CSVs and the processed CSV (`data/processed/vra_clean.csv`) **are not versioned** in this repository (see `.gitignore`) — too large, and reproducible from the source. See `src/utils.py::load_raw_vra_year` and notebooks `01`/`02` to reproduce the integration and cleaning.

## Composition

- **Raw integrated volume**: 875,976 rows × 12 columns (Jan-Dec/2022).
- **Volume after cleaning** (`vra_clean.csv`): 875,965 rows × 19 columns (11 genuine duplicates removed, see `docs/cleaning_decisions.md`).
- **Official analysis population** (`touches_brazil == True`, `load_clean_flights()` default): 865,203 rows (98.77% of the total), excludes legs with no endpoint at a Brazilian airport, which are mostly a registration artifact, not real cancellations (see Limitations).
- **Main columns**: `airline_icao`, `flight_number`, `authorization_code`, `line_type_code`, `origin_airport`, `destination_airport`, `scheduled_departure`, `actual_departure`, `scheduled_arrival`, `actual_arrival`, `flight_status`, `origin_region`, `destination_region`, `departure_delay_min`, `arrival_delay_min`, `is_extreme_delay`, `is_likely_data_error`, `touches_brazil`.
- Full column descriptions, cleaning decisions, and data-quality findings: `docs/cleaning_decisions.md`. Analytical scope and business questions: `docs/scope.md`.

## Collection process

Data is self-reported by the airlines themselves to ANAC (flight plans and actual times), not independently measured by a third party. This has direct implications for quality (see Limitations).

## Pre-processing applied

Summary (full details in `docs/cleaning_decisions.md`):

1. Integration of the 12 months, dropping `Código Justificativa` (100% null).
2. Renamed columns to English snake_case. Translated `flight_status` and region names (PT → EN).
3. Computed `departure_delay_min`/`arrival_delay_min` (actual − scheduled). Null for canceled flights.
4. Geographic enrichment: `origin_region`/`destination_region` via a mapping of the top 20 airports by volume (97.53% coverage). The rest are marked `"Other"`.
5. Removed 11 genuine duplicate rows (key: `airline_icao` + `flight_number` + `scheduled_departure` + `origin_airport`).
6. Flags `is_extreme_delay` (statistical threshold at p99.9) and `is_likely_data_error` (physical implausibility: delay > 72h, arrival before departure, or departure > 24h early) — no row removed by these criteria, only flagged.
7. `touches_brazil` flag (permanent, no row removed) to separate the official analysis population.

## Intended uses

- EDA and analytical storytelling on the punctuality and cancellation of Brazilian civil aviation in 2022 (see notebooks `01`-`03`).
- Performance comparison across airlines, regions, and operation types (domestic/international, passenger/cargo).

**Not recommended for**: real-time operational decisions, official airline-performance benchmarking without additional context (see Limitations below), or any use that treats the aggregate cancellation rate without the `touches_brazil` filter as if it were real operational cancellation.

## Known limitations and data-quality findings

- **`touches_brazil` (registration artifact)**: 1.23% of the dataset (10,762 rows) are legs with no endpoint in Brazil. Among them, the cancellation rate is 36.80% (vs. 3.46% for the rest); for Qatar Airways specifically, 99.96% of these legs show as canceled. Treated as an ANAC registration artifact, not a real cancellation. Excluded from the standard analysis population via `load_clean_flights(in_scope_only=True)`.
- **Regular-passenger vs. cargo/charter segmentation**: `GTI` (Atlas Air), `CKS` (Kalitta Air), and `PAM` (MAP Linhas Aéreas) are ACMI/cargo/regional air-taxi operators with a structurally different delay and cancellation profile from scheduled passenger airlines. Should not be compared directly without segmentation (see `docs/scope.md`).
- **Completeness gap**: `scheduled_arrival` is missing at the source for 19,866 of 810,510 completed flights (~2.45%) — not an error, just a field left unfilled at the source. See `docs/cleaning_decisions.md` for the full investigation.
- **Unconfirmed findings**: Qatar's cancellation spike in Nov-Dec/2022 coincides with the World Cup in Qatar (a reasonable hypothesis, not confirmed with an external source); the South region's cancellation disparity after removing cargo/charter (a new, uninvestigated finding, see Next Steps in `docs/scope.md`).
- Data is self-reported by the airlines, with no independent ANAC audit visible in the dataset itself; registration discrepancies (e.g., the `AAL 0905` case, with a swapped year in the date) confirm typing/system errors exist in the source.

## Maintenance

Static dataset (closed year 2022, no continuous updates planned). To extend to other years, `src/utils.py::load_raw_vra_year(year=...)` already supports any year whose `VRA_{year}{month}.csv` files follow the same layout, but the airport reference table (top 20) and the cargo/charter segmentation constants (`CARGO_CHARTER_AIRLINES`) were calibrated for 2022 and should be revalidated before reuse in another period.
