# Scope, Project 1: Brazilian Civil Aviation EDA (ANAC/VRA)

## Locked business questions

**Main:** Is there real seasonality in delay and cancellation between high and low season, and does it vary by airline?

**Secondary 1:** Does mean delay vary by airline? (ranking, with a minimum volume per carrier to avoid distortion from small carriers)

**Secondary 2:** Do international flights (`line_type_code = I`) delay more or less than domestic ones (`N`)?

**Secondary 3:** Is there regional delay disparity: major hubs vs. regional airports? *(depends on the region mapping, Phase 3: complete, 97.53% coverage via the top 20 airports)*

## Discarded questions/approaches, with reason

| Discarded | Reason |
|---|---|
| Using `authorization_code` (Código DI) as an analysis axis | Very low variance — 94.6% of records are a single value (`0`) |
| Deeply investigating the `X` code of `line_type_code` | Low volume (0.89%), not officially documented; treated as a residual category |
| Comparing delay by time of day | Not evaluated in this round; possible extension in a post-launch deep-dive phase |
| Clustering (K-means/hierarchical) to group airlines by operating profile | Evaluated and dropped for this version: only 3 outliers needed investigation (GTI, CKS, PAM), resolved via direct carrier-identity lookup — faster and more interpretable than clustering at this volume. Logged as a next step if the dataset grew to the point of having many suspect carriers (clustering would scale better than one-by-one manual investigation) |
| High vs. low season analysis with only 4 months of data | Dropped — 4 months covered only high season (Nov-Feb), no real contrast possible. Resolved by expanding to the full closed year 2022. |
| Breaking out cargo/charter by region or domestic/international | Evaluated and dropped for this version — only 3 carriers (GTI, CKS, PAM) split 41,921 flights; further breakdown would fall into low-volume cells, risking noise disguised as insight. Logged as a Next Steps candidate, not permanently dropped. |

## Scope decisions

- **Time window:** full closed year 2022 (Jan-Dec), 875,976 flights, all 12 months confirmed with no gaps. Decision changed from "4 months of high season" to the full year because the incremental cost was low (pipeline already validated) and the narrative payoff (real high-vs-low-season contrast) was high.
- **Data source:** official open data from ANAC (VRA: Voo Regular Ativo), not a pre-processed third-party dataset. Switched from the original Olist dataset for exactly this reason. See `guia-avaliacao-padrao-recrutador.md`, section 7, for the full rationale.
- **Language:** the whole project (columns, categorical values, README) in English, also targeting international roles.
- **Region mapping:** the top 20 airports by volume cover 97.53% of flights (origin OR destination). Airports outside the top 20 are marked `"Other"`.
- **Delay ranking by airline (Question 3):** the extremes of the ranking (`GTI`/Atlas Air, `CKS`/Kalitta Air, `PAM`/MAP Linhas Aéreas) are ACMI/charter cargo carriers and a regional Amazon air-taxi operator, not a data-entry error (confirmed via sample inspection and external carrier identification), but also not comparable to scheduled passenger airlines. **Decision: the README segments the main ranking to regular passenger carriers, with a separate note explaining why cargo/charter operators appear at the extremes due to a different business model, not inferior operational quality.**
- **Regional disparity (Question 4):** Southeast has the worst median delay (major hubs, more congestion). North nominally appears worse on cancellation (5.17%), but this is largely explained by traffic composition — 13.83% cargo/charter in the region (vs. 2.66%-4.40% elsewhere), driven by PAM. After removing cargo/charter, the ranking changes: **South becomes the region with the worst cancellation rate (3.18%) among regular carriers**, a new finding with no investigated explanation. **Decision: not investigated now (out of budget). Logged as a Next Steps candidate in the README, not as a lost question.**
- **Refinement of Question 2, flight duration does not explain the higher international variability:** controlling for `scheduled_duration_min` (short/medium/long), international flights remain more dispersed than domestic across every bucket (IQR ~1.5x larger consistently; standard deviation rises from 1.94x to 2.86x as duration increases). **Conclusion: part of the variability is structural to international operations (customs, connections, another country's air traffic), not just an effect of longer routes.** No domestic flights >6h in the dataset, consistent with Brazil's geography.
- **Regular-passenger vs. cargo/charter segmentation in Questions 1 and 2:** applied the same control already used in Questions 3 and 4. Result: the cargo/charter group (4.85% of volume, 41,921 flights) has a cancellation rate of 12.71%-18.27% and mean delay of 22.85 to 67.69 min every month, a completely different regime from the regular group (cancellation 1.79%-4.18%, mean delay -4.66 to +5.22 min). **Decision: the README's "main" table uses only the regular-passenger group (95.15% of volume), with the cargo/charter group reported separately, not mixed in.** In Question 2, the effect is small (4.04%→3.79%, only 0.66% of international volume is GTI/CKS/PAM), kept for methodological consistency, not because of large impact.
- **Framing "high season" in Question 1:** even with the regular group isolated, February remains among the year's best months and December the worst, both within the defined high season (Dec/Jan/Feb/Jul). **Decision: keep the high-season band in the chart only as a visual calendar reference, remove it from the causal explanation in the text.** The correct conclusion is "progressive growth through the year, consistent with post-pandemic recovery," not "cyclical seasonal pattern."
- **Analytical population (`touches_brazil`):** 1.23% of the dataset (10,762 rows) are flight legs with no endpoint in Brazil (e.g., Doha↔Luxembourg, recorded by ANAC likely as part of a rotation that touches Brazil on another leg). These rows have a 36.80% cancellation rate (vs. 3.46% for the rest), a registration artifact, not a real business signal. **Decision: all Phase 5 analyses filter on `touches_brazil == True`.** The column is kept in the dataset (nothing is removed), it's just excluded from the standard analysis population. The project's "official" cancellation rate goes from 3.87% (raw) to **3.46%** (`touches_brazil == True`).
