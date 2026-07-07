"""Utilidades compartilhadas entre os notebooks de EDA do projeto."""

from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

RAW_DATA_DIR = Path(__file__).resolve().parent.parent / "data" / "raw"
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

COLUMN_RENAME = {
    "ICAO Empresa Aérea": "airline_icao",
    "Número Voo": "flight_number",
    "Código Autorização (DI)": "authorization_code",
    "Código Tipo Linha": "line_type_code",
    "ICAO Aeródromo Origem": "origin_airport",
    "ICAO Aeródromo Destino": "destination_airport",
    "Partida Prevista": "scheduled_departure",
    "Partida Real": "actual_departure",
    "Chegada Prevista": "scheduled_arrival",
    "Chegada Real": "actual_arrival",
    "Situação Voo": "flight_status",
}

CARGO_CHARTER_AIRLINES = ["GTI", "CKS", "PAM"]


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


def _load_vra_month(path: Path, month_reference: str) -> pd.DataFrame:
    """Le um CSV mensal bruto do VRA, pulando a linha de metadado 'Atualizado em:' no topo.

    Tenta utf-8-sig primeiro (formato observado em todos os arquivos ate agora)
    e cai para latin-1 se o arquivo nao decodificar - alguns exports antigos da
    ANAC usam esse encoding.
    """
    read_kwargs = dict(
        sep=";",
        skiprows=1,  # linha "Atualizado em: ..."
        na_values=["null", "NULL", "N/A"],
        dtype=str,  # mantem tudo como string nesta fase de integracao
    )
    try:
        df = pd.read_csv(path, encoding="utf-8-sig", **read_kwargs)
    except UnicodeDecodeError:
        df = pd.read_csv(path, encoding="latin-1", **read_kwargs)
    df.insert(0, "month_reference", month_reference)
    return df


def load_raw_vra_year(year: int = 2022, raw_dir: Path | None = None) -> pd.DataFrame:
    """Carrega e integra os 12 arquivos mensais brutos do VRA de um ano.

    Espera arquivos nomeados `VRA_{year}{mes}.csv` (mes sem zero a esquerda,
    ex. `VRA_20221.csv` .. `VRA_202212.csv`) dentro de `raw_dir` (padrao:
    data/raw/ do projeto). Concatena os 12 meses, descarta `Código
    Justificativa` (100% nula, ver docs/cleaning_decisions.md) e renomeia as
    colunas para snake_case em ingles (`COLUMN_RENAME`).

    Retorna o dataframe "bruto integrado" -- ainda sem enriquecimento de
    regiao, sem calculo de atraso, sem traducao de flight_status/line_type_code
    e sem limpeza de duplicatas/erros de dado (essas etapas ficam em
    02_cleaning_and_enrichment.ipynb). Usado tanto para a carga principal
    (01_data_integration.ipynb) quanto para reconstruir o estado "antes da
    limpeza" na validacao before/after (02_cleaning_and_enrichment.ipynb).
    """
    if raw_dir is None:
        raw_dir = RAW_DATA_DIR

    files = {f"{year}-{m:02d}": f"VRA_{year}{m}.csv" for m in range(1, 13)}
    frames = [_load_vra_month(raw_dir / filename, month_reference) for month_reference, filename in files.items()]

    df = pd.concat(frames, ignore_index=True)
    df = df.drop(columns=["Código Justificativa"])
    df = df.rename(columns=COLUMN_RENAME)
    return df


def cancellation_rate(flight_status: pd.Series) -> float:
    """% de valores == 'cancelled' numa Series de flight_status."""
    return (flight_status == "cancelled").mean() * 100


def cancellation_rate_by_group(df: pd.DataFrame, group_col) -> pd.Series:
    """Taxa de cancelamento (%) de `df['flight_status']`, agrupada por `group_col`."""
    return df.groupby(group_col, observed=True)["flight_status"].apply(cancellation_rate)


def is_cargo_charter_mask(df: pd.DataFrame) -> pd.Series:
    """Mascara booleana identificando voos cargueiro/charter/air-taxi.

    Combina duas condicoes: `line_type_code` em ('C', 'G') (cargueiro por
    definicao oficial da ANAC) OU `airline_icao` em `CARGO_CHARTER_AIRLINES`
    (GTI/Atlas Air, CKS/Kalitta Air, PAM/MAP Linhas Aereas -- confirmados via
    inspecao manual como operadores ACMI/charter/air-taxi regional, mesmo
    quando registram voos com line_type_code N ou I). Ver docs/scope.md,
    secao de segmentacao passageiro regular x cargueiro/charter.
    """
    return df["line_type_code"].isin(["C", "G"]) | df["airline_icao"].isin(CARGO_CHARTER_AIRLINES)


def monthly_summary_table(df: pd.DataFrame) -> pd.DataFrame:
    """Tabela mensal de taxa de cancelamento, atraso (mediano/medio) e volume.

    Agrupa por `month_reference`: `cancellation_rate_pct` sobre todas as
    linhas do mes; `arrival_delay_median_min`/`arrival_delay_mean_min` sobre
    voos `flight_status == "completed"` com `arrival_delay_min` valido;
    `total_flights` como contagem simples de linhas do mes (todos os status).
    """
    cancel = cancellation_rate_by_group(df, "month_reference")

    completed = df[df["flight_status"] == "completed"]
    median_delay = completed.groupby("month_reference")["arrival_delay_min"].median()
    mean_delay = completed.groupby("month_reference")["arrival_delay_min"].mean()

    volume = df.groupby("month_reference").size()

    return pd.DataFrame(
        {
            "cancellation_rate_pct": cancel,
            "arrival_delay_median_min": median_delay,
            "arrival_delay_mean_min": mean_delay,
            "total_flights": volume,
        }
    ).round(2)


def group_performance_summary(
    df: pd.DataFrame,
    group_col,
    min_volume: int = 0,
    sort_by: str | None = None,
    ascending: bool = False,
) -> pd.DataFrame:
    """Resume volume, atraso mediano de chegada e taxa de cancelamento por grupo.

    `group_col` e a coluna (ou lista de colunas) usada no groupby. Retorna um
    DataFrame com `total_flights` (todos os status), `median_delay_min` (so
    `flight_status == "completed"` com `arrival_delay_min` valido) e
    `cancellation_rate_pct`. Grupos com `total_flights < min_volume` sao
    descartados. Se `sort_by` for informado, ordena o resultado por essa
    coluna (padrao: do maior para o menor).
    """
    volume = df.groupby(group_col, observed=True).size()

    completed = df[df["flight_status"] == "completed"]
    median_delay = completed.groupby(group_col, observed=True)["arrival_delay_min"].median()

    cancel_rate = cancellation_rate_by_group(df, group_col)

    summary = pd.concat(
        [
            volume.rename("total_flights"),
            median_delay.rename("median_delay_min"),
            cancel_rate.rename("cancellation_rate_pct"),
        ],
        axis=1,
    )
    summary = summary[summary["total_flights"] >= min_volume]

    if sort_by is not None:
        summary = summary.sort_values(sort_by, ascending=ascending)

    return summary


def plot_monthly_delay_and_cancellation(
    summary: pd.DataFrame,
    save_path: Path,
    suptitle: str,
    delay_subtitle: str = "",
    cancel_subtitle: str = "",
    highlight_idx: list[int] | None = None,
    highlight_mode: str = "span",
    highlight_label: str = "High season",
    show_volume: bool = False,
):
    """Grafico de 2 paineis (atraso mediano/medio | taxa de cancelamento) por mes.

    `summary` e o resultado de `monthly_summary_table` (index = month_reference).
    `highlight_idx` sao as posicoes (0-11) dos meses a destacar -- `highlight_mode`
    controla se isso vira uma faixa sombreada ("span") ou so uma linha vertical
    discreta ("line", usado quando marcar apenas o mes de calendario, sem sugerir
    causalidade sazonal -- ver docs/scope.md). `show_volume=True` sobrepoe o
    volume mensal como barras num eixo secundario no painel de atraso.

    Salva a figura em `save_path` e retorna o objeto `Figure`.
    """
    months = summary.index.tolist()
    x = range(len(months))
    highlight_idx = highlight_idx or []

    fig, (ax_delay, ax_cancel) = plt.subplots(1, 2, figsize=(15, 5.5))

    for ax in (ax_delay, ax_cancel):
        for idx in highlight_idx:
            label = highlight_label if idx == highlight_idx[0] else None
            if highlight_mode == "span":
                ax.axvspan(idx - 0.5, idx + 0.5, color="gold", alpha=0.25, zorder=0, label=label)
            else:
                ax.axvline(idx, color="goldenrod", linewidth=1, linestyle=":", alpha=0.7, zorder=0, label=label)

    ax_delay.plot(x, summary["arrival_delay_median_min"], marker="o", label="Median", color="tab:blue")
    ax_delay.plot(x, summary["arrival_delay_mean_min"], marker="s", label="Mean", color="tab:red")
    ax_delay.axhline(0, color="gray", linewidth=0.8, linestyle="--")
    ax_delay.set_title(f"Arrival delay by month (completed flights){delay_subtitle}")
    ax_delay.set_ylabel("arrival_delay_min")
    ax_delay.set_xticks(list(x))
    ax_delay.set_xticklabels(months, rotation=45)
    ax_delay.legend(loc="upper left")

    if show_volume:
        ax_volume = ax_delay.twinx()
        ax_volume.set_zorder(ax_delay.get_zorder() - 1)  # eixo de volume atras
        ax_delay.patch.set_visible(False)  # deixa o fundo do eixo de atraso transparente
        ax_volume.bar(x, summary["total_flights"], color="lightgray", alpha=0.6, width=0.6,
                      label="Total flight volume")
        ax_volume.set_ylabel("Total flight volume")
        ax_volume.set_ylim(0, summary["total_flights"].max() * 3)  # nao dominar o grafico
        ax_volume.legend(loc="upper right")

    ax_cancel.plot(x, summary["cancellation_rate_pct"], marker="o", color="tab:purple")
    ax_cancel.set_title(f"Cancellation rate by month{cancel_subtitle}")
    ax_cancel.set_ylabel("% cancelled")
    ax_cancel.set_xticks(list(x))
    ax_cancel.set_xticklabels(months, rotation=45)
    if highlight_idx:
        ax_cancel.legend()

    fig.suptitle(suptitle)
    fig.tight_layout()

    save_path = Path(save_path)
    save_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(save_path, dpi=120)
    return fig


def plot_region_delay_cancellation(summary: pd.DataFrame, subtitle: str, save_path: Path):
    """Barras lado a lado: atraso mediano e taxa de cancelamento por regiao.

    `summary` e o resultado de `group_performance_summary(df, "origin_region", ...)`
    (index = origin_region). `subtitle` complementa o titulo de cada painel, ex.
    "all airlines" ou "excluding cargo/charter". Salva a figura em `save_path`
    e retorna o objeto `Figure`.
    """
    fig, (ax_delay, ax_cancel) = plt.subplots(1, 2, figsize=(13, 5.5))

    ax_delay.bar(summary.index.astype(str), summary["median_delay_min"], color="tab:blue")
    ax_delay.axhline(0, color="gray", linewidth=0.8, linestyle="--")
    ax_delay.set_ylabel("Median arrival delay (min)")
    ax_delay.set_title(f"Median delay by region ({subtitle})")

    ax_cancel.bar(summary.index.astype(str), summary["cancellation_rate_pct"], color="tab:purple")
    ax_cancel.set_ylabel("% cancelled")
    ax_cancel.set_title(f"Cancellation rate by region ({subtitle})")

    fig.tight_layout()

    save_path = Path(save_path)
    save_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(save_path, dpi=120)
    return fig
