# P2-ML tune summary — 2026_12_06

Source: `reports/p2ml_ext_lvol_base_cad_2026_12_06.jsonl`

## CAD fold 2017 H 70 — base_lvol (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"cols": [57, 91]}` | 0.8801 | mean_daily_ic 0.8581, pooled_spearman 0.8512, topk_mean_y -2.7947, topk_mean_fwd -0.0858 | yes |

## CAD fold 2017 H 70 — lgb_huber_lvol (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.9411 | mean_daily_ic 0.9352, pooled_spearman 0.9302, topk_mean_y -2.3232, topk_mean_fwd -0.1676 | yes |

## CAD fold 2017 H 70 — ridge_lvol (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"alpha": 0.1}` | 0.7458 | mean_daily_ic 0.7428, pooled_spearman 0.7303, topk_mean_y -2.4984, topk_mean_fwd -0.0571 | yes |
| `{"alpha": 1.0}` | 0.7441 |  |  |
| `{"alpha": 10.0}` | 0.7420 |  |  |
| `{"alpha": 100.0}` | 0.7411 |  |  |

## CAD fold 2017 H 120 — base_lvol (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"cols": [57, 91]}` | 0.8960 | mean_daily_ic 0.8812, pooled_spearman 0.8728, topk_mean_y -2.7785, topk_mean_fwd -0.2128 | yes |

## CAD fold 2017 H 120 — lgb_huber_lvol (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.9435 | mean_daily_ic 0.9410, pooled_spearman 0.9345, topk_mean_y -2.2624, topk_mean_fwd -0.3982 | yes |

## CAD fold 2017 H 120 — ridge_lvol (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"alpha": 0.1}` | 0.7511 | mean_daily_ic 0.7496, pooled_spearman 0.7390, topk_mean_y -2.4884, topk_mean_fwd -0.1781 | yes |
| `{"alpha": 1.0}` | 0.7498 |  |  |
| `{"alpha": 10.0}` | 0.7483 |  |  |
| `{"alpha": 100.0}` | 0.7474 |  |  |

## CAD fold 2018 H 70 — base_lvol (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"cols": [57, 91]}` | 0.8631 | mean_daily_ic 0.8246, pooled_spearman 0.7932, topk_mean_y -2.3853, topk_mean_fwd -0.1937 | yes |

## CAD fold 2018 H 70 — lgb_huber_lvol (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.9374 | mean_daily_ic 0.9057, pooled_spearman 0.8858, topk_mean_y -2.0920, topk_mean_fwd -0.1730 | yes |

## CAD fold 2018 H 70 — ridge_lvol (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"alpha": 0.1}` | 0.7434 | mean_daily_ic 0.6009, pooled_spearman 0.5927, topk_mean_y -3.4292, topk_mean_fwd 0.0374 | yes |
| `{"alpha": 1.0}` | 0.7431 |  |  |
| `{"alpha": 10.0}` | 0.7416 |  |  |
| `{"alpha": 100.0}` | 0.7409 |  |  |

## CAD fold 2018 H 120 — base_lvol (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"cols": [57, 91]}` | 0.8882 | mean_daily_ic 0.8387, pooled_spearman 0.7935, topk_mean_y -2.3458, topk_mean_fwd -0.2276 | yes |

## CAD fold 2018 H 120 — lgb_huber_lvol (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.9465 | mean_daily_ic 0.9123, pooled_spearman 0.8887, topk_mean_y -2.0560, topk_mean_fwd -0.1963 | yes |

## CAD fold 2018 H 120 — ridge_lvol (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"alpha": 0.1}` | 0.7610 | mean_daily_ic 0.6026, pooled_spearman 0.5810, topk_mean_y -3.3145, topk_mean_fwd 0.0235 | yes |
| `{"alpha": 1.0}` | 0.7603 |  |  |
| `{"alpha": 10.0}` | 0.7582 |  |  |
| `{"alpha": 100.0}` | 0.7573 |  |  |

## CAD fold 2019 H 70 — base_lvol (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"cols": [57, 91]}` | 0.8348 | mean_daily_ic 0.8362, pooled_spearman 0.7400, topk_mean_y -2.5538, topk_mean_fwd 0.1849 | yes |

## CAD fold 2019 H 70 — lgb_huber_lvol (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.9092 | mean_daily_ic 0.9013, pooled_spearman 0.8130, topk_mean_y -2.2038, topk_mean_fwd 0.3036 | yes |

## CAD fold 2019 H 70 — ridge_lvol (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"alpha": 0.1}` | 0.5926 | mean_daily_ic 0.7529, pooled_spearman 0.6677, topk_mean_y -2.1710, topk_mean_fwd 0.2250 | yes |
| `{"alpha": 1.0}` | 0.5920 |  |  |
| `{"alpha": 10.0}` | 0.5909 |  |  |
| `{"alpha": 100.0}` | 0.5901 |  |  |

## CAD fold 2019 H 120 — base_lvol (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"cols": [57, 91]}` | 0.8508 | mean_daily_ic 0.8094, pooled_spearman 0.6213, topk_mean_y -2.5056, topk_mean_fwd 0.4452 | yes |

## CAD fold 2019 H 120 — lgb_huber_lvol (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.9219 | mean_daily_ic 0.8652, pooled_spearman 0.6757, topk_mean_y -2.2792, topk_mean_fwd 0.6796 | yes |

## CAD fold 2019 H 120 — ridge_lvol (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"alpha": 0.1}` | 0.5624 | mean_daily_ic 0.7267, pooled_spearman 0.5507, topk_mean_y -2.2193, topk_mean_fwd 0.6402 | yes |
| `{"alpha": 1.0}` | 0.5619 |  |  |
| `{"alpha": 10.0}` | 0.5608 |  |  |
| `{"alpha": 100.0}` | 0.5599 |  |  |

## CAD fold 2020 H 70 — base_lvol (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"cols": [57, 91]}` | 0.8610 | mean_daily_ic 0.7830, pooled_spearman 0.4964, topk_mean_y -2.4088, topk_mean_fwd 0.6406 | yes |

## CAD fold 2020 H 70 — lgb_huber_lvol (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.9312 | mean_daily_ic 0.8540, pooled_spearman 0.4950, topk_mean_y -2.2641, topk_mean_fwd 0.8507 | yes |

## CAD fold 2020 H 70 — ridge_lvol (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"alpha": 0.1}` | 0.7607 | mean_daily_ic 0.6653, pooled_spearman 0.5053, topk_mean_y -2.3190, topk_mean_fwd 0.5871 | yes |
| `{"alpha": 1.0}` | 0.7594 |  |  |
| `{"alpha": 10.0}` | 0.7564 |  |  |
| `{"alpha": 100.0}` | 0.7549 |  |  |

## CAD fold 2020 H 120 — base_lvol (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"cols": [57, 91]}` | 0.8740 | mean_daily_ic 0.8038, pooled_spearman 0.5224, topk_mean_y -2.5015, topk_mean_fwd 1.0995 | yes |

## CAD fold 2020 H 120 — lgb_huber_lvol (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.9370 | mean_daily_ic 0.8708, pooled_spearman 0.5639, topk_mean_y -2.3526, topk_mean_fwd 1.3765 | yes |

## CAD fold 2020 H 120 — ridge_lvol (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"alpha": 0.1}` | 0.7604 | mean_daily_ic 0.6745, pooled_spearman 0.5368, topk_mean_y -2.3909, topk_mean_fwd 1.2463 | yes |
| `{"alpha": 1.0}` | 0.7590 |  |  |
| `{"alpha": 10.0}` | 0.7565 |  |  |
| `{"alpha": 100.0}` | 0.7551 |  |  |

## CAD fold 2021 H 70 — base_lvol (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"cols": [57, 91]}` | 0.7603 | mean_daily_ic 0.8791, pooled_spearman 0.8618, topk_mean_y -3.0310, topk_mean_fwd 0.1499 | yes |

## CAD fold 2021 H 70 — lgb_huber_lvol (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.8161 | mean_daily_ic 0.9338, pooled_spearman 0.9175, topk_mean_y -2.7195, topk_mean_fwd 0.4123 | yes |

## CAD fold 2021 H 70 — ridge_lvol (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"alpha": 0.1}` | 0.6679 | mean_daily_ic 0.7654, pooled_spearman 0.7619, topk_mean_y -2.8441, topk_mean_fwd 0.4015 | yes |
| `{"alpha": 1.0}` | 0.6661 |  |  |
| `{"alpha": 10.0}` | 0.6621 |  |  |
| `{"alpha": 100.0}` | 0.6600 |  |  |

## CAD fold 2021 H 120 — base_lvol (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"cols": [57, 91]}` | 0.7560 | mean_daily_ic 0.8927, pooled_spearman 0.8688, topk_mean_y -3.0209, topk_mean_fwd 0.9492 | yes |

## CAD fold 2021 H 120 — lgb_huber_lvol (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.8093 | mean_daily_ic 0.9377, pooled_spearman 0.9102, topk_mean_y -2.7525, topk_mean_fwd 0.5495 | yes |

## CAD fold 2021 H 120 — ridge_lvol (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"alpha": 0.1}` | 0.6801 | mean_daily_ic 0.7704, pooled_spearman 0.7653, topk_mean_y -2.8650, topk_mean_fwd 0.9900 | yes |
| `{"alpha": 1.0}` | 0.6787 |  |  |
| `{"alpha": 10.0}` | 0.6759 |  |  |
| `{"alpha": 100.0}` | 0.6744 |  |  |

## CAD fold 2022 H 70 — base_lvol (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"cols": [57, 91]}` | 0.8773 | mean_daily_ic 0.8470, pooled_spearman 0.8031, topk_mean_y -2.9961, topk_mean_fwd 0.1463 | yes |

## CAD fold 2022 H 70 — lgb_huber_lvol (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.9362 | mean_daily_ic 0.9165, pooled_spearman 0.8889, topk_mean_y -2.6862, topk_mean_fwd 0.1428 | yes |

## CAD fold 2022 H 70 — ridge_lvol (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"alpha": 0.1}` | 0.7923 | mean_daily_ic 0.6177, pooled_spearman 0.5681, topk_mean_y -3.7681, topk_mean_fwd 0.1467 | yes |
| `{"alpha": 1.0}` | 0.7913 |  |  |
| `{"alpha": 10.0}` | 0.7880 |  |  |
| `{"alpha": 100.0}` | 0.7857 |  |  |

## CAD fold 2022 H 120 — base_lvol (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"cols": [57, 91]}` | 0.8992 | mean_daily_ic 0.8635, pooled_spearman 0.8258, topk_mean_y -3.0109, topk_mean_fwd 0.2550 | yes |

## CAD fold 2022 H 120 — lgb_huber_lvol (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.9426 | mean_daily_ic 0.9181, pooled_spearman 0.8854, topk_mean_y -2.6207, topk_mean_fwd 0.5309 | yes |

## CAD fold 2022 H 120 — ridge_lvol (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"alpha": 0.1}` | 0.7893 | mean_daily_ic 0.6268, pooled_spearman 0.5668, topk_mean_y -3.7709, topk_mean_fwd 0.2549 | yes |
| `{"alpha": 1.0}` | 0.7889 |  |  |
| `{"alpha": 10.0}` | 0.7867 |  |  |
| `{"alpha": 100.0}` | 0.7847 |  |  |

## CAD fold 2023 H 70 — base_lvol (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"cols": [57, 91]}` | 0.8541 | mean_daily_ic 0.7878, pooled_spearman 0.7630, topk_mean_y -3.1106, topk_mean_fwd 0.1406 | yes |

## CAD fold 2023 H 70 — lgb_huber_lvol (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.9155 | mean_daily_ic 0.8818, pooled_spearman 0.8682, topk_mean_y -2.7866, topk_mean_fwd 0.5349 | yes |

## CAD fold 2023 H 70 — ridge_lvol (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"alpha": 0.1}` | 0.6460 | mean_daily_ic 0.5891, pooled_spearman 0.5815, topk_mean_y -2.9826, topk_mean_fwd 0.1904 | yes |
| `{"alpha": 1.0}` | 0.6453 |  |  |
| `{"alpha": 10.0}` | 0.6432 |  |  |
| `{"alpha": 100.0}` | 0.6418 |  |  |

## CAD fold 2023 H 120 — base_lvol (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"cols": [57, 91]}` | 0.8664 | mean_daily_ic 0.8032, pooled_spearman 0.7806, topk_mean_y -3.1280, topk_mean_fwd 0.3207 | yes |

## CAD fold 2023 H 120 — lgb_huber_lvol (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.9107 | mean_daily_ic 0.8900, pooled_spearman 0.8788, topk_mean_y -2.8311, topk_mean_fwd 0.8177 | yes |

## CAD fold 2023 H 120 — ridge_lvol (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"alpha": 0.1}` | 0.6462 | mean_daily_ic 0.5979, pooled_spearman 0.5919, topk_mean_y -2.9896, topk_mean_fwd 0.2930 | yes |
| `{"alpha": 1.0}` | 0.6458 |  |  |
| `{"alpha": 10.0}` | 0.6444 |  |  |
| `{"alpha": 100.0}` | 0.6433 |  |  |

## CAD fold 2024 H 70 — base_lvol (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"cols": [57, 91]}` | 0.7875 | mean_daily_ic 0.7877, pooled_spearman 0.7688, topk_mean_y -2.7257, topk_mean_fwd 1.4687 | yes |

## CAD fold 2024 H 70 — lgb_huber_lvol (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.8823 | mean_daily_ic 0.8857, pooled_spearman 0.8817, topk_mean_y -2.5260, topk_mean_fwd 1.6233 | yes |

## CAD fold 2024 H 70 — ridge_lvol (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"alpha": 0.1}` | 0.5889 | mean_daily_ic 0.6228, pooled_spearman 0.6172, topk_mean_y -2.7412, topk_mean_fwd 1.5348 | yes |
| `{"alpha": 1.0}` | 0.5887 |  |  |
| `{"alpha": 10.0}` | 0.5875 |  |  |
| `{"alpha": 100.0}` | 0.5868 |  |  |

## CAD fold 2024 H 120 — base_lvol (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"cols": [57, 91]}` | 0.8105 | mean_daily_ic 0.8068, pooled_spearman 0.7838, topk_mean_y -2.7506, topk_mean_fwd 4.9834 | yes |

## CAD fold 2024 H 120 — lgb_huber_lvol (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.8910 | mean_daily_ic 0.8933, pooled_spearman 0.8798, topk_mean_y -2.5726, topk_mean_fwd 5.1967 | yes |

## CAD fold 2024 H 120 — ridge_lvol (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"alpha": 0.1}` | 0.6136 | mean_daily_ic 0.6272, pooled_spearman 0.6077, topk_mean_y -2.7494, topk_mean_fwd 4.7171 | yes |
| `{"alpha": 1.0}` | 0.6133 |  |  |
| `{"alpha": 10.0}` | 0.6122 |  |  |
| `{"alpha": 100.0}` | 0.6115 |  |  |

## CAD fold 2025 H 70 — base_lvol (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"cols": [57, 91]}` | 0.7988 | mean_daily_ic 0.7911, pooled_spearman 0.7199, topk_mean_y -2.8104, topk_mean_fwd 3.0445 | yes |

## CAD fold 2025 H 70 — lgb_huber_lvol (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.8952 | mean_daily_ic 0.8839, pooled_spearman 0.8329, topk_mean_y -2.5220, topk_mean_fwd 4.5158 | yes |

## CAD fold 2025 H 70 — ridge_lvol (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"alpha": 0.1}` | 0.6290 | mean_daily_ic 0.5973, pooled_spearman 0.5665, topk_mean_y -2.6526, topk_mean_fwd 4.0499 | yes |
| `{"alpha": 1.0}` | 0.6287 |  |  |
| `{"alpha": 10.0}` | 0.6270 |  |  |
| `{"alpha": 100.0}` | 0.6261 |  |  |

## CAD fold 2025 H 120 — base_lvol (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"cols": [57, 91]}` | 0.8158 | mean_daily_ic 0.8104, pooled_spearman 0.7323, topk_mean_y -2.9086, topk_mean_fwd 3.1616 | yes |

## CAD fold 2025 H 120 — lgb_huber_lvol (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.9029 | mean_daily_ic 0.8946, pooled_spearman 0.8576, topk_mean_y -2.6836, topk_mean_fwd 4.6973 | yes |

## CAD fold 2025 H 120 — ridge_lvol (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"alpha": 0.1}` | 0.6140 | mean_daily_ic 0.6010, pooled_spearman 0.5596, topk_mean_y -2.7446, topk_mean_fwd 4.1930 | yes |
| `{"alpha": 1.0}` | 0.6127 |  |  |
| `{"alpha": 10.0}` | 0.6082 |  |  |
| `{"alpha": 100.0}` | 0.6062 |  |  |

## CAD fold 2026 H 70 — base_lvol (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"cols": [57, 91]}` | 0.7800 | mean_daily_ic 0.8248, pooled_spearman 0.8047, topk_mean_y -3.3464, topk_mean_fwd 0.0531 | yes |

## CAD fold 2026 H 70 — lgb_huber_lvol (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.8804 | mean_daily_ic 0.8945, pooled_spearman 0.8805, topk_mean_y -2.9748, topk_mean_fwd -0.0569 | yes |

## CAD fold 2026 H 70 — ridge_lvol (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"alpha": 0.1}` | 0.6012 | mean_daily_ic 0.6362, pooled_spearman 0.6163, topk_mean_y -3.1058, topk_mean_fwd 0.0365 | yes |
| `{"alpha": 1.0}` | 0.6005 |  |  |
| `{"alpha": 10.0}` | 0.5977 |  |  |
| `{"alpha": 100.0}` | 0.5956 |  |  |

## CAD fold 2026 H 120 — base_lvol (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"cols": [57, 91]}` | 0.7874 | mean_daily_ic 0.8246, pooled_spearman 0.7993, topk_mean_y -3.2457, topk_mean_fwd 0.1335 | yes |

## CAD fold 2026 H 120 — lgb_huber_lvol (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.8893 | mean_daily_ic 0.8929, pooled_spearman 0.8807, topk_mean_y -3.1001, topk_mean_fwd 0.0878 | yes |

## CAD fold 2026 H 120 — ridge_lvol (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"alpha": 0.1}` | 0.6182 | mean_daily_ic 0.6271, pooled_spearman 0.6096, topk_mean_y -3.0708, topk_mean_fwd 0.0277 | yes |
| `{"alpha": 1.0}` | 0.6172 |  |  |
| `{"alpha": 10.0}` | 0.6138 |  |  |
| `{"alpha": 100.0}` | 0.6116 |  |  |

