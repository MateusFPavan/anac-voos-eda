# Decisões de Limpeza — Projeto 1: EDA Aviação Civil Brasileira (ANAC/VRA)

**Status: Fase 4 concluída.** Documento fechado nesta seção — mudanças futuras (se
houver) entram como adendo, não reescrita.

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
- **Atraso extremo (`is_extreme_delay`):** limiar definido em `p99.9` = 921 min
  (~15,3h), escolhido porque entre p99 (144 min) e p99.9 há um salto de 6,4x,
  evidenciando uma cauda estatisticamente distinta do restante da distribuição. Nenhuma
  linha removida — só flag.
- **Erro de dado implausível (`is_likely_data_error`):** *(em investigação)* — valor
  máximo observado (~730 dias de atraso) é claramente erro de registro de horário, não
  atraso real. Tratado como coluna separada de `is_extreme_delay`, para não misturar
  atraso genuinamente extremo com erro de gravação. `arrival_delay_min`/
  `departure_delay_min` são setados como nulo apenas nessas linhas, sem remover a linha
  do dataset.

## Achado Qatar — explicado (não é mais "não confirmado")

**Qatar Airways (`QTR`): taxa de cancelamento caiu de 58,32% (I/G) / 55,98% (geral)
para 17,09%-18,48% quando restrita a `touches_brazil == True`.** A causa raiz: dos
voos QTR com `touches_brazil == False` (etapas tipo Doha↔Luxemburgo, Doha↔Madri, sem
ponta no Brasil), 99,96% estavam marcados como cancelados — quase certeza de artefato
de registro (a ANAC parece cadastrar etapas inteiras de rotações de carga
internacionais mesmo quando não tocam o Brasil, mas sem acompanhar operacionalmente
essas pernas específicas). **Não é exclusivo da Qatar** — é um padrão sistêmico:
`touches_brazil == False` tem 36,80% de cancelamento no dataset inteiro, contra 3,46%
em `touches_brazil == True`. Qatar é só o caso mais extremo desse padrão geral (maior
concentração de linhas `touches_brazil == False`: 2.307 de 10.762, ~21% do total).

**Ação:** `touches_brazil` criada como coluna permanente (nenhuma linha removida).
Todas as análises de EDA (Fase 5 em diante) filtram `touches_brazil == True` como
população padrão — ver decisão de escopo em `docs/scope.md`.

Hipótese adicional sinalizada (não confirmada, não necessária pra resolver o achado
principal): a concentração de cancelamento QTR em nov-dez (72,88% vs 47,46% no resto
do ano, com volume quase dobrando) coincide com a janela da Copa do Mundo no Catar
(20/nov–18/dez/2022) — possível voos extras programados para o evento. Mantida como
nota de contexto, não como afirmação no README.

## Checagens de integridade — resultado

**Duplicatas:** 24.280 linhas em 3.998 grupos pela chave `airline_icao` +
`flight_number` + `scheduled_departure` + `origin_airport`. **99,9% (24.258 linhas)
são artefato do comportamento do pandas** — `duplicated()` trata `NaT == NaT` como
igual, então voos internacionais/charter sem `scheduled_departure` preenchido
(companhias como SWQ, TAM) colidem entre si sem serem duplicatas reais. **22 linhas
(11 pares) tinham colisão genuína** — removidas mantendo a 1ª ocorrência de cada par
(11 linhas removidas). Shape final: **875.965 linhas × 18 colunas**.

**Limiar de `is_extreme_delay` recalculado:** o cálculo original (p99.9 = 921min) foi
feito antes da criação de `is_likely_data_error`, então dado corrompido (ex: `AAL
0905`) poderia estar contaminando o limiar. Recalculado sobre 810.510 voos completados
sem erro de dado: **novo p99.9 = 916min** (diferença de apenas 5min do original —
confirma que o limiar antigo não estava materialmente distorcido, mas a correção era
metodologicamente correta de se fazer). 810 voos marcados com o novo limiar. Conflito
de flag (`is_extreme_delay=True` e `is_likely_data_error=True` na mesma linha)
verificado como **zero casos** após a correção.

**Códigos/aeroportos de volume muito baixo (candidatos a erro, não confirmados):**
`VCV` (1 voo), `1ED`/`1DE` (2 voos — código de companhia iniciando com dígito, levemente
atípico), `UNKY`/`UMMS` (1 voo cada, prováveis aeroportos estrangeiros em rota
internacional rara). Nenhuma ação tomada — volume irrelevante para qualquer métrica
agregada do projeto. Registrado aqui como nota de limitação, não como problema
resolvido.

**Consistência estrutural:** 0 casos de `actual_arrival < actual_departure` (dataset
limpo nesse aspecto). **107 casos de `actual_departure` mais de 24h antes do
`scheduled_departure`** — indício de erro de data na origem (ex: THY 6409, IBE 6827).
Incorporados ao `is_likely_data_error`.

**Erro de dado confirmado com causa raiz identificada:** entre os 10 casos de atraso
>72h, o voo `AAL 0905` tem `actual_departure`/`actual_arrival` datados de 2024 enquanto
o previsto é 2022 — erro de digitação de ano na fonte, não atraso real. Esse é o
exemplo concreto que evidenciou a necessidade de separar `is_likely_data_error` de
`is_extreme_delay`.

**`is_likely_data_error`:** 117 linhas (10 extremos >72h + 107 de partida
implausivelmente adiantada, sem sobreposição com os 0 casos de chegada-antes-da-
partida). `departure_delay_min`/`arrival_delay_min` zerados (nulos) apenas nessas
linhas, sem remover a linha do dataset.

**Correção de ordem aplicada:** o limiar de `is_extreme_delay` (p99.9) foi
originalmente calculado *antes* da criação de `is_likely_data_error`, o que significa
que dado corrompido (como o erro do `AAL 0905`) poderia ter distorcido o próprio
limiar. Recalculado usando só linhas confiáveis (`is_likely_data_error == False`).
`is_extreme_delay` também foi forçado para `False` em qualquer linha marcada como
`is_likely_data_error`, evitando o conflito de duas flags `True` numa linha cujo valor
de atraso já foi zerado por suspeita de erro.

## Lacuna de completude confirmada (não é erro de dado, é ausência na fonte)

**`line_type_code`:** 2 valores nulos (voos TAM cancelados SBKP↔SBGR sem código
preenchido) — comportamento benigno, sem padrão suspeito, mantido como está.

**19.866 voos completados (de 810.510, ~2,45%) têm `arrival_delay_min` nulo por
motivo diferente de `is_likely_data_error`.** Investigado e confirmado: 100% dessas
linhas têm `scheduled_arrival` ausente na fonte bruta da ANAC (`actual_arrival` está
preenchido, o voo aconteceu, só não há horário previsto registrado pra calcular o
atraso). Confirmado também que `is_likely_data_error` está corretamente contido dentro
desse conjunto de nulos (94 das 19.866, <0,5%) — nenhum caso de `is_likely_data_error`
com valor de atraso preenchido.

**Implicação prática:** `.dropna()` em `arrival_delay_min` continua sendo o filtro
correto para gráficos/estatísticas de atraso (boxplot, mediana, etc.) — não deve ser
substituído por `is_likely_data_error == False`, porque são critérios de exclusão
diferentes (ausência de dado vs. erro de dado confirmado) e a troca reintroduziria o
bug do boxplot vazio. Mantido como está.

## Validação final (before/after)

Comparação entre dataset bruto integrado (875.976 linhas) e `vra_clean.csv` final
(875.965 linhas):

| Métrica | Before | After | Diferença |
|---|---|---|---|
| Total de linhas | 875.976 | 875.965 | −11 (duplicatas) |
| Taxa de cancelamento | 3,8656% | 3,8653% | negligível |
| Atraso mediano (chegada) | −4,0 min | −4,0 min | 0 (idêntico — robusto a outlier) |
| Atraso médio (chegada) | 3,877 min | 2,657 min | −1,22 min |

A única divergência real (média de atraso, −31%) foi **validada com residual zero**:
reconstruindo a mesma lógica de exclusão (117 linhas de erro de dado + 11 duplicatas)
no dataset bruto, o resultado bateu exatamente com `vra_clean.csv` (média 2,6572min,
mediana −4,0min, n=810.502 nos dois casos). A queda na média é 100% explicada pela
invalidação dos registros de erro de dado (que incluíam atrasos de até ~730 dias,
puxando a média bruta pra cima) — a mediana não se moveu porque é robusta a esse tipo
de outlier extremo. Distribuição por mês: apenas os 7 meses que continham duplicatas
mudaram, na quantidade exata removida.

**Limpeza validada sem divergência inexplicada. Fase 4 concluída.**

## Tradução de valores categóricos (PT → EN)

- `flight_status`: `REALIZADO` → `completed`, `CANCELADO` → `cancelled`,
  `NÃO INFORMADO` → `not_informed`
- Região: `Sudeste` → `Southeast`, `Nordeste` → `Northeast`, `Sul` → `South`,
  `Norte` → `North`, `Centro-Oeste` → `Midwest`, `Other` → `Other`

## Tipos de dado (dtype)

Datas convertidas para `datetime64`, colunas de atraso para `float`, 7 colunas
categóricas para `category`. **Nota importante:** ao recarregar `vra_clean.csv` em
notebooks futuros, os tipos não são preservados automaticamente pelo CSV — é necessário
reconverter (`parse_dates` nas colunas de data, `.astype('category')` nas categóricas)
toda vez que o arquivo for aberto. Documentado em célula de markdown no próprio
notebook.
