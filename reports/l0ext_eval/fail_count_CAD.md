# WI-098 — family eval `fail_count` (CAD) [PROVISIONAL]

- Generated (UTC): 2026-11-19T20:02:54Z
- Family columns: `fail_count_20`
- Baseline: event panel WITHOUT all 7 families' columns (delta trap); arm: baseline + this family's columns joined at each event's detection bar.
- Statistic: fold-paired OOF delta — AUC (`b_hold`) / rank-IC (`xsec_vol_rank_bin`, regression path); learner `xgboost`, h8
- BH-FDR alpha=0.05, m = targets x learners x markets = 4

| market | target | learner | h | base | arm | delta | p | FDR | folds | feats |
| :--- | :--- | :--- | ---: | ---: | ---: | ---: | ---: | :--- | ---: | ---: |
| CAD | `b_hold` | xgboost | 8 | 0.6181 | 0.6181 | +0.0000 | 1 |  | 5 | 44 |
| CAD | `xsec_vol_rank_bin` | xgboost | 8 | 0.6437 | 0.6437 | +0.0000 | 1 |  | 5 | 44 |

## Footer

- START_UTC: 2026-11-19T19:58:30Z
- END_UTC: 2026-11-19T20:02:54Z
- core: 323.9s of 8550s cap
- NEXT_ALLOWED_RUN_UTC: 2026-11-19T20:32Z (burst < 1 core-h)
- Verdict PROVISIONAL — advisory until admin ratification.
- PREDICTIVE ONLY (D-023 layer 1) — no trading/economic claim.

