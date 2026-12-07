# WI-098 — family eval `cusum_flag` (USD) [PROVISIONAL]

- Generated (UTC): 2026-11-19T19:05:27Z
- Family columns: `cusum_flag`, `cusum_stat`
- Baseline: event panel WITHOUT all 7 families' columns (delta trap); arm: baseline + this family's columns joined at each event's detection bar.
- Statistic: fold-paired OOF delta — AUC (`b_hold`) / rank-IC (`xsec_vol_rank_bin`, regression path); learner `xgboost`, h8
- BH-FDR alpha=0.05, m = targets x learners x markets = 4

| market | target | learner | h | base | arm | delta | p | FDR | folds | feats |
| :--- | :--- | :--- | ---: | ---: | ---: | ---: | ---: | :--- | ---: | ---: |
| USD | `xsec_vol_rank_bin` | xgboost | 8 | 0.6410 | 0.6448 | +0.0038 | 0.0244 |  | 5 | 45 |
| USD | `b_hold` | xgboost | 8 | 0.6255 | 0.6244 | -0.0010 | 0.348 |  | 5 | 45 |

## Footer

- START_UTC: 2026-11-19T19:01:37Z
- END_UTC: 2026-11-19T19:05:27Z
- core: 278.9s of 8550s cap
- NEXT_ALLOWED_RUN_UTC: 2026-11-19T19:35Z (burst < 1 core-h)
- Verdict PROVISIONAL — advisory until admin ratification.
- PREDICTIVE ONLY (D-023 layer 1) — no trading/economic claim.

