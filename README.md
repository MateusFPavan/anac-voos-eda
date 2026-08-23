# Brazilian Aviation Delays Rose 58% in 2022: Driven by Capacity, Not the Calendar

Exploratory analysis of 876K official ANAC flight records testing whether
delay is seasonal, and finding a different driver instead.

![Monthly delay and cancellation, 2022](reports/figures/monthly_delay_and_cancellation_passenger_only.png)

## Problem

Airlines and regulators typically plan capacity around Brazil's conventional
high season (Dec-Feb, Jul). This project tests that assumption against a full
year of official 2022 flight data, then asks three follow-up questions: do
international flights underperform domestic ones, is a single cross-airline
punctuality ranking valid, and is regional disparity real or a traffic-mix
artifact.

## Key results

- **Mean delay rose 58% from January to December 2022** (from 3.9 to 6.2 min),
  tracking a 39% surge in national air traffic (ANAC), not a seasonal
  spike. February and July, both high season, posted the year's lowest delay.
- International flights aren't later on average. They're 2-3x more
  *variable*, even controlling for flight duration.
- A single airline ranking is misleading: the three highest-delay carriers
  are cargo/charter operators, not underperforming passenger airlines.
- One region's high cancellation rate is explained by traffic composition.
  A second region's remains a genuine, unresolved anomaly.

## Data

Official open data from ANAC (Brazil's civil aviation regulator): 12 monthly
files for 2022, ~876K flight-leg records, not a pre-cleaned third-party
dataset. [Source](https://www.gov.br/anac/pt-br/assuntos/dados-e-estatisticas/historico-de-voos) ·
[Data card](docs/DATA_CARD.md). No sample is bundled. Raw files must be
downloaded (see *How to run*).

## Approach

Integrate 12 monthly files, then enrich with airport-to-region mapping, then clean
(correcting a scoping error that had inflated one airline's cancellation rate
3x, and validating every step against the raw data), then analyze four business
questions. Full methodology: [`docs/technical_report.md`](docs/technical_report.md).
Narrated walkthrough: [`notebooks/04_narrative_walkthrough.ipynb`](notebooks/04_narrative_walkthrough.ipynb).
Full technical investigation: [`notebooks/03_eda.ipynb`](notebooks/03_eda.ipynb).

## Repository structure

```
├── data/{raw,processed}/    # not versioned — see How to run
├── notebooks/
│   ├── 01_data_integration.ipynb
│   ├── 02_cleaning_and_enrichment.ipynb
│   ├── 03_eda.ipynb                    # technical investigation
│   └── 04_narrative_walkthrough.ipynb  # read-without-running summary
├── src/utils.py              # shared loading/cleaning/plotting functions
├── reports/figures/          # exported charts
└── docs/                     # DATA_CARD, SETUP, technical_report, scope,
                               # cleaning_decisions, one_pager
```

## How to run

```bash
git clone https://github.com/MateusFPavan/anac-voos-eda.git
cd anac-voos-eda
python -m venv .venv && .venv\Scripts\Activate.ps1  # Windows; see SETUP.md for macOS/Linux
pip install -r requirements.txt
```

Download the 12 monthly 2022 CSVs from the ANAC link above into `data/raw/`,
then reproduce the main result:

```bash
jupyter nbconvert --to notebook --execute --inplace notebooks/01_data_integration.ipynb
jupyter nbconvert --to notebook --execute --inplace notebooks/02_cleaning_and_enrichment.ipynb
jupyter nbconvert --to notebook --execute --inplace notebooks/03_eda.ipynb
```

Full setup, pinned dependencies, and troubleshooting: [`docs/SETUP.md`](docs/SETUP.md).

## Stack

`Python` `pandas` `matplotlib` `seaborn` `Jupyter`

## Limitations & next steps

Single-year data during an atypical post-pandemic recovery. Patterns aren't
confirmed against other years yet. Two findings remain open: the
Jan/Jun/Nov cancellation spikes, and one region's unexplained cancellation
rate. Full list: [`docs/technical_report.md`](docs/technical_report.md#7-limitations).

## License & contact

Code: [MIT](LICENSE). Data: Brazilian federal open data (ANAC), used with
attribution (see [`docs/DATA_CARD.md`](docs/DATA_CARD.md)). Author:
[Mateus Fardin Pavan](https://github.com/MateusFPavan) · one-page summary:
[`docs/one_pager.md`](docs/one_pager.md).
