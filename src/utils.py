"""Utilidades compartilhadas entre os notebooks de EDA do projeto."""

from pathlib import Path

import pandas as pd

PROCESSED_DATA_PATH = Path(__file__).resolve().parent.parent / "data" / "processed" / "vra_clean.csv"

DATE_COLUMNS = [
    "scheduled_departure",
    "actual_departure",
    "scheduled_arrival",
    "actual_arrival",
]

CATEGORY_COLUMNS = [
    "airline_icao",
    "origin_airport",
    "destination_airport",
    "line_type_code",
    "flight_status",
    "origin_region",
    "destination_region",
]


def load_clean_flights(in_scope_only: bool = True) -> pd.DataFrame:
    """Carrega data/processed/vra_clean.csv com os tipos corretos.

    O CSV nao preserva dtype: aqui datas voltam a datetime64 (parse_dates) e as
    colunas categoricas voltam a category, porque isso se perde no round-trip
    por CSV (ver nota em docs/cleaning_decisions.md).

    in_scope_only=True (padrao) filtra touches_brazil == True, que e a
    populacao oficial de analise do projeto (ver docs/scope.md) -- voos
    registrados na ANAC sem nenhuma ponta no Brasil sao majoritariamente
    artefato de registro (99,96% deles aparecem como cancelados no caso da
    Qatar Airways), nao cancelamento real.

    Use in_scope_only=False apenas de forma proposital, quando o objetivo e
    justamente olhar para fora dessa populacao -- por exemplo, para reproduzir
    a comparacao que expos a anomalia de cancelamento da Qatar (taxa geral vs.
    taxa restrita a touches_brazil == True). Fora desse tipo de caso, qualquer
    EDA do projeto deve usar o padrao (True).
    """
    df = pd.read_csv(
        PROCESSED_DATA_PATH,
        parse_dates=DATE_COLUMNS,
        dtype={"authorization_code": str},
    )

    for col in CATEGORY_COLUMNS:
        df[col] = df[col].astype("category")

    if in_scope_only:
        df = df[df["touches_brazil"]].reset_index(drop=True)

    return df
