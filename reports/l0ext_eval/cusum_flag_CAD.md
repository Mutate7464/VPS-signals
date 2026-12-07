# WI-098 — family eval `cusum_flag` (CAD) [PROVISIONAL]

- Generated (UTC): 2026-11-19T19:05:27Z
- Family columns: `cusum_flag`, `cusum_stat`
- Baseline: event panel WITHOUT all 7 families' columns (delta trap); arm: baseline + this family's columns joined at each event's detection bar.
- Statistic: fold-paired OOF delta — AUC (`b_hold`) / rank-IC (`xsec_vol_rank_bin`, regression path); learner `xgboost`, h8
- BH-FDR alpha=0.05, m = targets x learners x markets = 4

| market | target | learner | h | base | arm | delta | p | FDR | folds | feats |
| :--- | :--- | :--- | ---: | ---: | ---: | ---: | ---: | :--- | ---: | ---: |
| CAD | `xsec_vol_rank_bin` | xgboost | 8 | 0.6437 | 0.6437 | +0.0000 | 0.999 |  | 5 | 45 |
| CAD | `b_hold` | xgboost | 8 | 0.6181 | 0.6085 | -0.0096 | 0.203 |  | 5 | 45 |

## Footer

- START_UTC: 2026-11-19T19:01:37Z
- END_UTC: 2026-11-19T19:05:27Z
- core: 278.9s of 8550s cap
- NEXT_ALLOWED_RUN_UTC: 2026-11-19T19:35Z (burst < 1 core-h)
- Verdict PROVISIONAL — advisory until admin ratification.
- PREDICTIVE ONLY (D-023 layer 1) — no trading/economic claim.

