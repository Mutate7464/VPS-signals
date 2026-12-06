# WI-098 — `cusum_flag` consolidated summary [PROVISIONAL]

- Generated (UTC): 2026-11-19T19:05:27Z
- Markets: USD, CAD; BH family m = 4 (2 targets x 1 learner(s) x 2 markets)

## Prune probe — baseline kept-set Δ arm kept-set (family columns only)

| market | family | diff | family-only |
| :--- | :--- | :--- | :--- |
| USD | `clv` | — | OK |
| USD | `connors_rsi` | — | OK |
| USD | `cusum_flag` | `cusum_flag` | OK |
| USD | `fail_count` | — | OK |
| USD | `nr_flags` | `nr4` | OK |
| USD | `stoch_rsi` | — | OK |
| USD | `swing_levels` | — | OK |
| CAD | `clv` | — | OK |
| CAD | `connors_rsi` | — | OK |
| CAD | `cusum_flag` | `cusum_flag` | OK |
| CAD | `fail_count` | — | OK |
| CAD | `nr_flags` | `nr4` | OK |
| CAD | `stoch_rsi` | — | OK |
| CAD | `swing_levels` | — | OK |

## Cells (all markets)

| market | target | learner | h | base | arm | delta | p | FDR | folds | feats |
| :--- | :--- | :--- | ---: | ---: | ---: | ---: | ---: | :--- | ---: | ---: |
| USD | `xsec_vol_rank_bin` | xgboost | 8 | 0.6410 | 0.6448 | +0.0038 | 0.0244 |  | 5 | 45 |
| CAD | `xsec_vol_rank_bin` | xgboost | 8 | 0.6437 | 0.6437 | +0.0000 | 0.999 |  | 5 | 45 |
| USD | `b_hold` | xgboost | 8 | 0.6255 | 0.6244 | -0.0010 | 0.348 |  | 5 | 45 |
| CAD | `b_hold` | xgboost | 8 | 0.6181 | 0.6085 | -0.0096 | 0.203 |  | 5 | 45 |

## Decision statistic (PROVISIONAL) — cross-market min delta

| target | learner | min delta | markets |
| :--- | :--- | ---: | :--- |
| `b_hold` | xgboost | -0.0096 | USD, CAD |
| `xsec_vol_rank_bin` | xgboost | +0.0000 | USD, CAD |

## Footer

- START_UTC: 2026-11-19T19:01:37Z
- END_UTC: 2026-11-19T19:05:27Z
- core: 278.9s of 8550s cap
- NEXT_ALLOWED_RUN_UTC: 2026-11-19T19:35Z (burst < 1 core-h)
- Verdict PROVISIONAL — advisory until admin ratification.
- PREDICTIVE ONLY (D-023 layer 1) — no trading/economic claim.

