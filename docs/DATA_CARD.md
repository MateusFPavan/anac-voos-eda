# Data Card — VRA (Voo Regular Ativo), ANAC, ano 2022

## Resumo

Dados de voos de companhias aéreas que operam no Brasil, referentes ao ano
fechado de 2022 (jan-dez), publicados pela ANAC (Agência Nacional de Aviação
Civil) no seu portal de dados abertos. Cada linha é uma etapa de voo (uma
perna, não uma viagem completa), com horário previsto e real de partida e
chegada, status (realizado/cancelado/não informado) e identificadores de
companhia, aeródromo e tipo de linha.

## Fonte e licença

- **Fonte**: [VRA — Voo Regular Ativo](https://www.gov.br/anac/pt-br/acesso-a-informacao/dados-abertos/areas-de-atuacao/voos-e-operacoes-aereas/voo-regular-ativo-vra), portal de dados abertos da ANAC (órgão do governo federal brasileiro).
- **Arquivos brutos**: `VRA_2022{1..12}.csv`, baixados diretamente do portal, um por mês.
- **Licença dos dados brutos**: dado público governamental brasileiro, disponibilizado sob a Lei de Acesso à Informação (LAI, Lei 12.527/2011). A ANAC não anexa uma licença explícita tipo Creative Commons ao dataset; o uso aqui é para fins analíticos/educacionais, com atribuição à fonte.
- **Licença deste repositório (código, notebooks, documentação)**: MIT — ver [`LICENSE`](../LICENSE) na raiz do projeto. A licença do código não se estende aos dados brutos da ANAC, que permanecem sob os termos do órgão de origem.
- Os CSVs brutos e o CSV processado (`data/processed/vra_clean.csv`) **não são versionados** neste repositório (ver `.gitignore`) — grandes demais e reproduzíveis a partir da fonte. Ver `src/utils.py::load_raw_vra_year` e os notebooks `01`/`02` para reproduzir a integração e limpeza.

## Composição

- **Volume bruto integrado**: 875.976 linhas × 12 colunas (jan-dez/2022).
- **Volume após limpeza** (`vra_clean.csv`): 875.965 linhas × 19 colunas (11 duplicatas genuínas removidas — ver `docs/cleaning_decisions.md`).
- **População oficial de análise** (`touches_brazil == True`, padrão de `load_clean_flights()`): 865.203 linhas (98,77% do total) — exclui etapas sem nenhuma ponta em aeródromo brasileiro, que são majoritariamente artefato de registro, não cancelamento real (ver seção de Limitações).
- **Colunas principais**: `airline_icao`, `flight_number`, `authorization_code`, `line_type_code`, `origin_airport`, `destination_airport`, `scheduled_departure`, `actual_departure`, `scheduled_arrival`, `actual_arrival`, `flight_status`, `origin_region`, `destination_region`, `departure_delay_min`, `arrival_delay_min`, `is_extreme_delay`, `is_likely_data_error`, `touches_brazil`.
- Descrição completa de cada coluna, decisões de limpeza e achados de qualidade de dado: `docs/cleaning_decisions.md`. Escopo analítico e perguntas de negócio: `docs/scope.md`.

## Processo de coleta

Os dados são autodeclarados pelas próprias companhias aéreas à ANAC (planos de
voo e horários realizados), não medidos independentemente por um terceiro. Isso
tem implicações diretas na qualidade (ver Limitações).

## Pré-processamento aplicado

Resumo (detalhes completos em `docs/cleaning_decisions.md`):

1. Integração dos 12 meses, descarte de `Código Justificativa` (100% nula).
2. Renomeação de colunas para snake_case em inglês; tradução de `flight_status` e nomes de região (PT → EN).
3. Cálculo de `departure_delay_min`/`arrival_delay_min` (real − previsto); nulos para voos cancelados.
4. Enriquecimento geográfico: `origin_region`/`destination_region` via mapeamento dos top 20 aeródromos por volume (97,53% de cobertura); demais marcados `"Other"`.
5. Remoção de 11 linhas de duplicata genuína (chave `airline_icao` + `flight_number` + `scheduled_departure` + `origin_airport`).
6. Flags `is_extreme_delay` (limiar estatístico p99.9) e `is_likely_data_error` (implausibilidade física: atraso > 72h, chegada antes da partida, ou partida > 24h adiantada) — nenhuma linha removida por esses critérios, só marcada.
7. Flag `touches_brazil` (permanente, nenhuma linha removida) para separar a população oficial de análise.

## Usos pretendidos

- EDA e storytelling analítico sobre pontualidade e cancelamento da aviação civil brasileira em 2022 (ver notebooks `01`-`03`).
- Comparação de desempenho entre companhias, regiões e tipos de operação (doméstico/internacional, passageiro/cargueiro).

**Não recomendado para**: decisões operacionais em tempo real, benchmarking oficial de desempenho de companhias sem contexto adicional (ver Limitações abaixo), ou qualquer uso que trate a taxa de cancelamento agregada sem o filtro `touches_brazil` como se fosse cancelamento operacional real.

## Limitações e achados de qualidade de dado conhecidos

- **`touches_brazil` (artefato de registro)**: 1,23% do dataset (10.762 linhas) são etapas sem nenhuma ponta no Brasil. Entre elas, a taxa de cancelamento é 36,80% (vs. 3,46% no restante) — para a Qatar Airways especificamente, 99,96% dessas etapas aparecem como canceladas. Tratado como artefato de registro da ANAC, não cancelamento real; excluído da população padrão de análise via `load_clean_flights(in_scope_only=True)`.
- **Segmentação passageiro regular x cargueiro/charter**: `GTI` (Atlas Air), `CKS` (Kalitta Air) e `PAM` (MAP Linhas Aéreas) são operadores ACMI/cargueiro/air-taxi regional com perfil de atraso e cancelamento estruturalmente diferente de companhias de passageiros regulares — não devem ser comparados diretamente sem segmentação (ver `docs/scope.md`).
- **Lacuna de completude**: `scheduled_arrival` ausente em ~4,5% das linhas mesmo para voos com status "completed" — não é erro, é campo não preenchido na fonte.
- **Achados não confirmados**: pico de cancelamento da Qatar em nov-dez/2022 coincide com a Copa do Mundo no Catar (hipótese razoável, não confirmada com fonte externa); disparidade de cancelamento em South pós-remoção de cargueiro/charter (achado novo, não investigado — ver Próximos Passos em `docs/scope.md`).
- Dados são autodeclarados pelas companhias, sem auditoria independente da ANAC visível no próprio dataset — discrepâncias de registro (ex. o caso `AAL 0905`, com ano da data trocado) confirmam que erros de digitação/sistema existem na fonte.

## Manutenção

Dataset estático (ano fechado 2022, sem atualização contínua planejada). Para
estender a outros anos, `src/utils.py::load_raw_vra_year(year=...)` já suporta
qualquer ano cujos arquivos `VRA_{year}{mes}.csv` sigam o mesmo layout —
mas a tabela de referência de aeródromos (top 20) e as constantes de segmentação
cargueiro/charter (`CARGO_CHARTER_AIRLINES`) foram calibradas para 2022 e devem
ser revalidadas antes de reutilizar em outro período.
