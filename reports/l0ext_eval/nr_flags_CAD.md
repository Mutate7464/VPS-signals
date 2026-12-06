# WI-098 — family eval `nr_flags` (CAD) [PROVISIONAL]

- Generated (UTC): 2026-11-19T18:27:21Z
- Family columns: `nr4`, `nr7`
- Baseline: event panel WITHOUT all 7 families' columns (delta trap); arm: baseline + this family's columns joined at each event's detection bar.
- Statistic: fold-paired OOF delta — AUC (`b_hold`) / rank-IC (`xsec_vol_rank_bin`, regression path); learner `xgboost`, h8
- BH-FDR alpha=0.05, m = targets x learners x markets = 4

| market | target | learner | h | base | arm | delta | p | FDR | folds | feats |
| :--- | :--- | :--- | ---: | ---: | ---: | ---: | ---: | :--- | ---: | ---: |
| CAD | `xsec_vol_rank_bin` | xgboost | 8 | 0.6437 | 0.6429 | -0.0008 | 0.188 |  | 5 | 45 |
| CAD | `b_hold` | xgboost | 8 | 0.6181 | 0.6153 | -0.0028 | 0.67 |  | 5 | 45 |

## Footer

- START_UTC: 2026-11-19T18:19:26Z
- END_UTC: 2026-11-19T18:27:21Z
- core: 571.1s of 8550s cap
- NEXT_ALLOWED_RUN_UTC: 2026-11-19T18:57Z (burst < 1 core-h)
- Verdict PROVISIONAL — advisory until admin ratification.
- PREDICTIVE ONLY (D-023 layer 1) — no trading/economic claim.

