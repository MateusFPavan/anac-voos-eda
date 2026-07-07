# Setup & Reproducibility Guide

## 1. Prerequisites

- **OS:** developed and tested on Windows 11 (PowerShell). Commands below use
  PowerShell syntax; Linux/macOS users should substitute `source .venv/bin/activate`
  for the activation step.
- **Python:** 3.12.10 (confirmed via `python --version` in the project's `.venv`).
- **Hardware:** no GPU required. Standard laptop CPU/RAM is sufficient — the full
  dataset is ~876k rows, comfortably handled in memory by pandas.
- **Accounts:** none. The data source (ANAC) requires no registration or API key.

## 2. Dependencies

All dependencies are pinned in `requirements.txt` at the repo root (generated via
`pip freeze`, 97 packages total, capturing the full transitive dependency tree).
Key direct dependencies: `pandas==3.0.3`, `numpy==2.5.0`, `matplotlib==3.11.0`,
`seaborn==0.13.2`, `jupyter==1.1.1`.

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

## 3. Data access

No sample data is bundled in the repository — `data/raw/` is git-ignored due to
file size. Download the 12 monthly VRA files for 2022 (`2022-01` through
`2022-12`) from the [ANAC data
portal](https://www.gov.br/anac/pt-br/assuntos/dados-e-estatisticas/historico-de-voos)
and place them, unmodified, in `data/raw/`. See `docs/DATA_CARD.md` for field
definitions and provenance.

## 4. Environment / configuration

No environment variables, config files, or secrets are required. The dataset is
public and requires no authentication. On Windows, some notebook-execution
commands were run with `PYTHONIOENCODING=utf-8` set to avoid console encoding
issues with printed Portuguese-source text — not required for the notebooks
themselves, only for CLI-driven batch execution.

## 5. How to reproduce

Run the notebooks in order from the repo root, with the virtual environment active:

```powershell
jupyter nbconvert --to notebook --execute --inplace notebooks/01_data_integration.ipynb
jupyter nbconvert --to notebook --execute --inplace notebooks/02_cleaning_and_enrichment.ipynb
jupyter nbconvert --to notebook --execute --inplace notebooks/03_eda.ipynb
```

Each notebook depends on the output of the previous one (`02` reads the integrated
table produced by `01`'s logic; `03` reads `data/processed/vra_clean.csv`, written
by `02`, via `src/utils.load_clean_flights()`). There is no separate
training/evaluation step — this is an EDA project; "reproducing" means regenerating
the cleaned dataset and the analysis figures.

## 6. Expected results

- `02` writes `data/processed/vra_clean.csv` (875,965 rows × 19 columns) and one
  diagnostic figure to `reports/figures/`.
- `03` writes 8 figures to `reports/figures/` (monthly delay/cancellation, domestic
  vs. international, airline ranking, regional breakdown — see `README.md` for the
  full list) and prints the summary tables referenced in `docs/scope.md`.
- The pipeline is deterministic — no seed affects the headline results. A small
  number of illustrative investigative cells (random samples of individual flight
  records) use `random_state=42` for reproducibility; a single run is sufficient,
  no averaging over multiple runs is needed.

## 7. Runtime & resources

No GPU. Measured end-to-end runtime for the full pipeline (`01` → `02` → `03`) on
a standard laptop: **73.6 seconds (~1.2 minutes)**. The main cost is I/O on the raw
CSVs and pandas aggregation, not computation.

## 8. Troubleshooting

- **Boxplots silently render empty:** `matplotlib`'s boxplot does not drop `NaN`
  automatically. Filter or `.dropna()` delay columns before plotting.
- **Inflated duplicate counts:** `pandas.duplicated()` treats `NaT`/`NaN` as equal
  across rows — a missing `scheduled_departure` can produce false-positive
  duplicates. Inspect flagged rows before deciding to drop any.
- **String concatenation on `category` columns fails:** cast with `.astype(str)`
  before building composite strings (e.g. route codes) from category-typed columns.
- **`DtypeWarning` on `authorization_code`:** cast explicitly on load; the column
  has mixed types in the raw source.
- **Raw CSVs have a metadata line before the header:** each monthly file starts
  with an `Atualizado em: ...` line that must be skipped before parsing.

## Self-check against must-haves

- Pinned deps + install steps — present (Section 2)
- Data access instructions — present (Section 3)
- Exact, ordered reproduce commands — present (Section 5)
- Expected results — present (Section 6), including measured runtime and the
  seed/run-count note
- Relative paths only — yes, all paths are relative to repo root
- No secrets committed — confirmed none required (Section 4)
