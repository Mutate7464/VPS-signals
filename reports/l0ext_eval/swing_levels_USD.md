# WI-098 — family eval `swing_levels` (USD) [PROVISIONAL]

- Generated (UTC): 2026-11-19T20:22:05Z
- Family columns: `dist_to_swing_hi_atr`, `dist_to_swing_lo_atr`, `dist_ret50_atr`, `dist_ret75_atr`
- Baseline: event panel WITHOUT all 7 families' columns (delta trap); arm: baseline + this family's columns joined at each event's detection bar.
- Statistic: fold-paired OOF delta — AUC (`b_hold`) / rank-IC (`xsec_vol_rank_bin`, regression path); learner `xgboost`, h8
- BH-FDR alpha=0.05, m = targets x learners x markets = 4

| market | target | learner | h | base | arm | delta | p | FDR | folds | feats |
| :--- | :--- | :--- | ---: | ---: | ---: | ---: | ---: | :--- | ---: | ---: |
| USD | `b_hold` | xgboost | 8 | 0.6255 | 0.6255 | +0.0000 | 1 |  | 5 | 44 |
| USD | `xsec_vol_rank_bin` | xgboost | 8 | 0.6410 | 0.6410 | +0.0000 | 1 |  | 5 | 44 |

## Footer

- START_UTC: 2026-11-19T20:18:02Z
- END_UTC: 2026-11-19T20:22:05Z
- core: 296.9s of 8550s cap
- NEXT_ALLOWED_RUN_UTC: 2026-11-19T20:52Z (burst < 1 core-h)
- Verdict PROVISIONAL — advisory until admin ratification.
- PREDICTIVE ONLY (D-023 layer 1) — no trading/economic claim.

