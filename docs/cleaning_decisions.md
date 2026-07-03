# Decisões de Limpeza — Projeto 1: EDA Aviação Civil Brasileira (ANAC/VRA)

Documento vivo — atualizado conforme a Fase 4 avança. Cada decisão tem o motivo
registrado, não só a regra, para que qualquer pessoa (inclusive eu, mais tarde) entenda
o porquê sem precisar reconstruir o raciocínio.

## Colunas descartadas

| Coluna | Motivo |
|---|---|
| `Código Justificativa` | 100% nula (literal `"N/A"`) em todos os 12 meses — sem uso analítico |

## Colunas tratadas como secundárias (mantidas, não usadas como eixo de análise)

| Coluna | Motivo |
|---|---|
| `authorization_code` (antigo Código DI) | 94,6% dos registros são um único valor (`0`); baixíssima variância. Dicionário oficial não totalmente confirmado (valores observados nos dados: `0,1,2,3,4,6,7,9,D,E` não batem exatamente com nenhuma referência encontrada) |

## Correção de documentação

`line_type_code`: o dicionário inicial (baseado em IAC 1504, 8 valores) não batia com
os dados reais nem com a documentação oficial atual da ANAC. Versão validada (4 valores
oficiais + 1 residual):

| Valor | Significado | % nos dados |
|---|---|---|
| `N` | Doméstica Mista | 82,54% |
| `I` | Internacional Mista | 11,85% |
| `C` | Doméstica Cargueira | 2,37% |
| `G` | Internacional Cargueira | 2,34% |
| `X` | Não documentado — categoria residual | 0,89% |

## Regras de cálculo de atraso

- **Voos cancelados:** `departure_delay_min`/`arrival_delay_min` = nulo (não têm
  horário real). Taxa de cancelamento calculada separadamente, geral e por companhia.
  Taxa geral 2022: **3,87%** (33.862 de 875.976 voos).
- **Atrasos negativos** (chegada antes do previsto): mantidos com o valor real, sem
  zerar — informação legítima de voo adiantado.
- **Atraso extremo (`is_extreme_delay`):** limiar inicial definido em `p99.9` = 921 min
  (~15,3h), escolhido porque entre p99 (144 min) e p99.9 há um salto de 6,4x,
  evidenciando uma cauda estatisticamente distinta do restante da distribuição.
  Recalculado depois para `p99.9` = **916 min**, usando só voos sem
  `is_likely_data_error` (o cálculo original incluía os próprios erros de dado, que
  inflavam a cauda). Nenhuma linha removida — só flag. Forçado para `False` em todas as
  linhas onde `is_likely_data_error = True` (as duas flags não podem coincidir).
- **Erro de dado implausível (`is_likely_data_error`):** critério = `arrival_delay_min`
  > 72h (4320 min) OU `actual_arrival < actual_departure` OU `actual_departure` mais de
  24h antes do `scheduled_departure`. **117 linhas** marcadas (10 + 0 + 107,
  respectivamente, sem sobreposição). Confirmado manualmente: um dos casos extremos
  tinha `actual_departure`/`actual_arrival` datados de 2024 com previsto em 2022 —
  erro de digitação de ano na fonte, não atraso real. `arrival_delay_min`/
  `departure_delay_min` setados como nulo apenas nessas 117 linhas, sem remover a linha
  do dataset.

## Achado sinalizado para investigação (ainda não confirmado como insight)

**Qatar Airways (`QTR`): 55,97% de taxa de cancelamento, 4.919 voos** — volume alto o
suficiente para ser estatisticamente relevante, mas alto o suficiente para levantar
suspeita de artefato de dado (ex: code-share registrado sob o código errado, ou rota
anunciada e nunca operada). Inspecionada uma amostra aleatória de 10 cancelamentos
(flight_number, rota, mês, horário previsto) sem encontrar um padrão óbvio de erro de
registro. **Ainda não tratar como insight de negócio até uma investigação mais
aprofundada** (ex.: cruzar com notícias/eventos do período, checar se é sazonal).

## Checagens de integridade

- **Duplicatas:** checagem por `airline_icao` + `flight_number` + `scheduled_departure`
  + `origin_airport` encontrou 24.280 linhas em 3.998 grupos, mas **99,9% disso
  (24.258 linhas) é artefato de `scheduled_departure` nulo** — o pandas trata `NaT`
  como igual a `NaT` em `duplicated()`, então voos sem horário previsto colidem entre
  si sem serem duplicatas reais. Apenas **22 linhas (11 pares) são colisão genuína**
  com horário real preenchido; removidas mantendo a 1ª ocorrência de cada par (11
  linhas removidas ao final).
- **Consistência estrutural:** 0 casos de `actual_arrival < actual_departure`
  (fisicamente impossível); **107 casos** de `actual_departure` mais de 24h antes do
  `scheduled_departure` (indício de erro de data na fonte) — incorporados ao critério
  de `is_likely_data_error` acima.

## Tradução de valores categóricos (PT → EN)

- `flight_status`: `REALIZADO` → `completed`, `CANCELADO` → `cancelled`,
  `NÃO INFORMADO` → `not_informed`
- Região: `Sudeste` → `Southeast`, `Nordeste` → `Northeast`, `Sul` → `South`,
  `Norte` → `North`, `Centro-Oeste` → `Midwest`, `Other` → `Other`

## Tipos de dado (dtype)

Datas convertidas para `datetime64`, colunas de atraso para `float`, colunas
categóricas (`airline_icao`, `origin_airport`, `destination_airport`, `line_type_code`,
`flight_status`, `origin_region`, `destination_region`) para `category`. **Nota
importante:** ao recarregar `vra_clean.csv` em notebooks futuros, os tipos não são
preservados automaticamente pelo CSV — é necessário reconverter (`parse_dates` nas
colunas de data, `.astype("category")` nas categóricas) toda vez que o arquivo for
aberto.

## Validação before/after (dataset bruto integrado vs. `vra_clean.csv` final)

| Métrica | Antes (875.976 linhas) | Depois (875.965 linhas) |
|---|---|---|
| Taxa de cancelamento | 3,8656% | 3,8653% |
| Atraso mediano (chegada, completos) | -4,0 min | -4,0 min (idêntico) |
| Atraso médio (chegada, completos) | 3,877 min | 2,657 min |

A queda na média (não a mediana, que é robusta a outliers) foi reconciliada
matematicamente: reconstruindo o dataset bruto sem as 117 linhas de erro de dado e sem
as 11 duplicatas genuínas, a média bate **exatamente** com `vra_clean.csv` (2,6572 min,
resíduo zero). A distribuição de voos por mês também varia só nos 7 meses que
continham as 11 duplicatas removidas, cada um com a diferença exata esperada. Limpeza
validada — nenhuma divergência inexplicada.
