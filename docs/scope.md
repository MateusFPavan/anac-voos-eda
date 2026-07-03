# Escopo — Projeto 1: EDA Aviação Civil Brasileira (ANAC/VRA)

## Perguntas de negócio travadas

**Principal:** Existe sazonalidade real de atraso e cancelamento entre alta e baixa
temporada, e isso varia por companhia aérea?

**Secundária 1:** Atraso médio varia por companhia aérea? (ranking, com volume mínimo
por empresa pra evitar distorção de empresa pequena)

**Secundária 2:** Voos internacionais (`line_type_code = I`) atrasam mais ou menos que
domésticos (`N`)?

**Secundária 3:** Existe disparidade regional de atraso — grandes hubs vs aeroportos
regionais? *(depende do mapeamento de região, Fase 3 — concluída, 97,53% de cobertura
via top 20 aeroportos)*

## Perguntas/abordagens descartadas, com motivo

| Descartado | Motivo |
|---|---|
| Usar `authorization_code` (Código DI) como eixo de análise | Baixíssima variância — 94,6% dos registros são um único valor (`0`) |
| Investigar profundamente o código `X` de `line_type_code` | Baixo volume (0,89%), não documentado oficialmente; tratado como categoria residual |
| Comparar atraso por horário do dia | Não avaliado nesta rodada; possível extensão na fase de aprofundamento pós-lançamento |
| Análise alta x baixa temporada com apenas 4 meses de dado | Descartado — 4 meses cobriam só alta temporada (nov-fev), não permitia contraste real. Resolvido expandindo para ano fechado 2022. |

## Decisões de escopo

- **Janela temporal:** ano fechado 2022 (jan-dez), 875.976 voos, 12 meses confirmados
  sem falha. Decisão trocada de "4 meses de alta temporada" para ano completo porque o
  custo incremental era baixo (pipeline já validado) e o retorno narrativo
  (contraste real alta x baixa temporada) era alto.
- **Fonte de dados:** dados oficiais abertos da ANAC (VRA — Voo Regular Ativo), não um
  dataset pré-processado de terceiros. Trocado do dataset Olist original justamente por
  esse motivo — ver `guia-avaliacao-padrao-recrutador.md`, seção 7, para o racional
  completo.
- **Idioma:** todo o projeto (colunas, valores categóricos, README) em inglês, visando
  também vagas internacionais.
- **Mapeamento de região:** top 20 aeroportos por volume cobrem 97,53% dos voos
  (origem OU destino). Aeroportos fora do top 20 marcados como `"Other"`.
