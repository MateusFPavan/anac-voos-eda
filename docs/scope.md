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
| Clustering (K-means/hierárquico) para agrupar companhias por perfil operacional | Avaliado e descartado nesta versão: só 3 outliers precisavam de investigação (GTI, CKS, PAM), resolvidos com busca direta de identidade da companhia — mais rápido e interpretável que clustering pra esse volume. Registrado como próximo passo caso o dataset crescesse a ponto de ter muitas empresas suspeitas (aí clustering escalaria melhor que investigação manual uma a uma) |
| Análise alta x baixa temporada com apenas 4 meses de dado | Descartado — 4 meses cobriam só alta temporada (nov-fev), não permitia contraste real. Resolvido expandindo para ano fechado 2022. |
| Quebrar cargueiro/charter por região ou doméstico/internacional | Avaliado e descartado nesta versão — só 3 companhias (GTI, CKS, PAM) dividem 41.921 voos; quebra adicional cairia em células de volume baixo, risco de ruído travestido de insight. Registrado como candidato de Próximos Passos, não descartado de vez. |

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
- **Ranking de atraso por companhia (Pergunta 3):** os extremos do ranking (`GTI`/Atlas
  Air, `CKS`/Kalitta Air, `PAM`/MAP Linhas Aéreas) são cargueiros ACMI/charter e
  air-taxi regional amazônico — não erro de registro (confirmado via inspeção de
  amostra e identificação externa das companhias), mas também não comparáveis a
  companhias de passageiros com malha fixa. **Decisão: o README segmenta o ranking
  principal entre companhias de passageiros regulares, com nota separada explicando por
  que cargueiros/charter aparecem nos extremos por diferença de modelo de negócio, não
  qualidade operacional inferior.**
- **Disparidade regional (Pergunta 4):** Southeast tem pior atraso mediano (grandes
  hubs, mais congestionamento). North aparece nominalmente pior em cancelamento
  (5,17%), mas isso é majoritariamente explicado por composição de tráfego — 13,83% de
  carga/charter na região (vs. 2,66%-4,40% nas demais), puxado pela PAM. Após remover
  cargueiro/charter, o ranking muda: **South vira a região com pior cancelamento
  (3,18%) entre companhias regulares** — achado novo, sem explicação investigada.
  **Decisão: não investigar agora (fora do orçamento); registrar como candidato de
  Próximos Passos no README, não como questão perdida.**
- **Refinamento da Pergunta 2 — duração de voo não explica a maior variabilidade
  internacional:** controlando por `scheduled_duration_min` (curto/médio/longo),
  internacional continua mais disperso que doméstico em toda faixa (IQR ~1,5x maior de
  forma consistente; desvio padrão sobe de 1,94x pra 2,86x conforme a duração aumenta).
  **Conclusão: parte da variabilidade é estrutural da operação internacional
  (alfândega, conexão, tráfego aéreo de outro país), não só efeito de rota mais longa.**
  Sem voos domésticos >6h no dataset — consistente com a geografia do Brasil.
- **Segmentação passageiro regular x cargueiro/charter nas Perguntas 1 e 2:** aplicado
  o mesmo controle já usado nas Perguntas 3 e 4. Resultado: grupo cargueiro/charter
  (4,85% do volume, 41.921 voos) tem cancelamento 12,71%-18,27% e atraso médio de
  22,85 a 67,69 min todo mês — regime completamente diferente do grupo regular
  (cancelamento 1,79%-4,18%, atraso médio −4,66 a +5,22 min). **Decisão: a tabela
  "principal" do README usa só o grupo de passageiros regulares (95,15% do volume),
  com o grupo cargueiro/charter reportado separadamente, não misturado.** Na Pergunta
  2, o efeito é pequeno (4,04%→3,79%, só 0,66% do volume internacional é
  GTI/CKS/PAM) — mantido por consistência metodológica, não por impacto grande.
- **Enquadramento de "alta temporada" na Pergunta 1:** mesmo com o grupo regular
  isolado, fevereiro continua entre os melhores meses do ano e dezembro o pior —
  ambos dentro da alta temporada definida (dez/jan/fev/jul). **Decisão: manter a
  faixa de alta temporada no gráfico só como referência visual de calendário, remover
  da explicação causal no texto.** A conclusão correta é "crescimento progressivo ao
  longo do ano, consistente com retomada pós-pandemia", não "padrão sazonal
  cíclico".
- **População analítica (`touches_brazil`):** 1,23% do dataset (10.762 linhas) são
  etapas de voo sem nenhuma ponta no Brasil (ex: Doha↔Luxemburgo, registradas pela ANAC
  provavelmente por fazerem parte de uma rotação que toca o Brasil em outra etapa).
  Essas linhas têm taxa de cancelamento de 36,80% (vs 3,46% no restante) — artefato de
  registro, não sinal de negócio real. **Decisão: todas as análises da Fase 5 filtram
  `touches_brazil == True`.** A coluna é mantida no dataset (nada é removido), só não
  entra na população padrão de análise. Taxa de cancelamento "oficial" do projeto
  passa de 3,87% (bruta) para **3,46%** (`touches_brazil == True`).
