# P2-ML tune summary — 2026_12_06

Source: `reports/p2ml_ext_lvol_base_usd_2026_12_06.jsonl`

## USD fold 2017 H 70 — base_lvol (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"cols": [57, 91]}` | 0.7166 | mean_daily_ic 0.6248, pooled_spearman 0.6039, topk_mean_y -3.5315, topk_mean_fwd 0.0965 | yes |

## USD fold 2017 H 70 — lgb_huber_lvol (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.8586 | mean_daily_ic 0.8446, pooled_spearman 0.8027, topk_mean_y -3.0400, topk_mean_fwd 0.2033 | yes |

## USD fold 2017 H 70 — ridge_lvol (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"alpha": 0.1}` | 0.6892 |  |  |
| `{"alpha": 1.0}` | 0.6896 |  |  |
| `{"alpha": 10.0}` | 0.6900 |  |  |
| `{"alpha": 100.0}` | 0.6901 | mean_daily_ic 0.5667, pooled_spearman 0.5647, topk_mean_y -3.0181, topk_mean_fwd -0.0975 | yes |

## USD fold 2017 H 120 — base_lvol (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"cols": [57, 91]}` | 0.7680 | mean_daily_ic 0.6738, pooled_spearman 0.6351, topk_mean_y -3.4968, topk_mean_fwd 0.1190 | yes |

## USD fold 2017 H 120 — lgb_huber_lvol (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.8762 | mean_daily_ic 0.8506, pooled_spearman 0.7954, topk_mean_y -2.7891, topk_mean_fwd 0.0427 | yes |

## USD fold 2017 H 120 — ridge_lvol (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"alpha": 0.1}` | 0.7178 |  |  |
| `{"alpha": 1.0}` | 0.7179 |  |  |
| `{"alpha": 10.0}` | 0.7178 |  |  |
| `{"alpha": 100.0}` | 0.7179 | mean_daily_ic 0.5722, pooled_spearman 0.5627, topk_mean_y -2.7907, topk_mean_fwd -0.2862 | yes |

## USD fold 2018 H 70 — base_lvol (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"cols": [57, 91]}` | 0.6569 | mean_daily_ic 0.6472, pooled_spearman 0.5340, topk_mean_y -3.1536, topk_mean_fwd 0.0063 | yes |

## USD fold 2018 H 70 — lgb_huber_lvol (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.8569 | mean_daily_ic 0.8276, pooled_spearman 0.7498, topk_mean_y -2.4434, topk_mean_fwd -0.1733 | yes |

## USD fold 2018 H 70 — ridge_lvol (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"alpha": 0.1}` | 0.6049 |  |  |
| `{"alpha": 1.0}` | 0.6058 |  |  |
| `{"alpha": 10.0}` | 0.6072 |  |  |
| `{"alpha": 100.0}` | 0.6077 | mean_daily_ic 0.3447, pooled_spearman 0.3244, topk_mean_y -2.3607, topk_mean_fwd -0.3060 | yes |

## USD fold 2018 H 120 — base_lvol (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"cols": [57, 91]}` | 0.7095 | mean_daily_ic 0.6885, pooled_spearman 0.5309, topk_mean_y -3.1418, topk_mean_fwd 0.0194 | yes |

## USD fold 2018 H 120 — lgb_huber_lvol (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.8678 | mean_daily_ic 0.8467, pooled_spearman 0.7865, topk_mean_y -2.4813, topk_mean_fwd -0.3178 | yes |

## USD fold 2018 H 120 — ridge_lvol (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"alpha": 0.1}` | 0.6239 |  |  |
| `{"alpha": 1.0}` | 0.6245 |  |  |
| `{"alpha": 10.0}` | 0.6255 |  |  |
| `{"alpha": 100.0}` | 0.6259 | mean_daily_ic 0.3576, pooled_spearman 0.3196, topk_mean_y -2.4268, topk_mean_fwd -0.4134 | yes |

## USD fold 2019 H 70 — base_lvol (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"cols": [57, 91]}` | 0.6487 | mean_daily_ic 0.6767, pooled_spearman 0.4585, topk_mean_y -2.7147, topk_mean_fwd 0.1469 | yes |

## USD fold 2019 H 70 — lgb_huber_lvol (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.8200 | mean_daily_ic 0.8334, pooled_spearman 0.6492, topk_mean_y -2.5238, topk_mean_fwd -0.0875 | yes |

## USD fold 2019 H 70 — ridge_lvol (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"alpha": 0.1}` | 0.3112 |  |  |
| `{"alpha": 1.0}` | 0.3113 |  |  |
| `{"alpha": 10.0}` | 0.3115 | mean_daily_ic 0.5712, pooled_spearman 0.4104, topk_mean_y -1.8307, topk_mean_fwd -0.4547 | yes |
| `{"alpha": 100.0}` | 0.3115 |  |  |

## USD fold 2019 H 120 — base_lvol (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"cols": [57, 91]}` | 0.6756 | mean_daily_ic 0.6640, pooled_spearman 0.3549, topk_mean_y -2.6590, topk_mean_fwd 0.2346 | yes |

## USD fold 2019 H 120 — lgb_huber_lvol (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.8344 | mean_daily_ic 0.7782, pooled_spearman 0.4778, topk_mean_y -2.4198, topk_mean_fwd -0.2012 | yes |

## USD fold 2019 H 120 — ridge_lvol (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"alpha": 0.1}` | 0.2879 | mean_daily_ic 0.5485, pooled_spearman 0.2655, topk_mean_y -1.9257, topk_mean_fwd -0.3756 | yes |
| `{"alpha": 1.0}` | 0.2876 |  |  |
| `{"alpha": 10.0}` | 0.2866 |  |  |
| `{"alpha": 100.0}` | 0.2861 |  |  |

## USD fold 2020 H 70 — base_lvol (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"cols": [57, 91]}` | 0.7243 | mean_daily_ic 0.6965, pooled_spearman 0.3988, topk_mean_y -2.2359, topk_mean_fwd 0.7388 | yes |

## USD fold 2020 H 70 — lgb_huber_lvol (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.8725 | mean_daily_ic 0.7869, pooled_spearman 0.3725, topk_mean_y -2.1002, topk_mean_fwd 1.1513 | yes |

## USD fold 2020 H 70 — ridge_lvol (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"alpha": 0.1}` | 0.5900 | mean_daily_ic 0.6240, pooled_spearman 0.4069, topk_mean_y -2.1803, topk_mean_fwd 1.0289 | yes |
| `{"alpha": 1.0}` | 0.5898 |  |  |
| `{"alpha": 10.0}` | 0.5888 |  |  |
| `{"alpha": 100.0}` | 0.5879 |  |  |

## USD fold 2020 H 120 — base_lvol (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"cols": [57, 91]}` | 0.7654 | mean_daily_ic 0.7168, pooled_spearman 0.4054, topk_mean_y -2.3143, topk_mean_fwd 2.2030 | yes |

## USD fold 2020 H 120 — lgb_huber_lvol (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.8862 | mean_daily_ic 0.7971, pooled_spearman 0.4155, topk_mean_y -1.9993, topk_mean_fwd 3.6037 | yes |

## USD fold 2020 H 120 — ridge_lvol (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"alpha": 0.1}` | 0.5972 | mean_daily_ic 0.6373, pooled_spearman 0.4324, topk_mean_y -2.3255, topk_mean_fwd 2.6937 | yes |
| `{"alpha": 1.0}` | 0.5972 |  |  |
| `{"alpha": 10.0}` | 0.5966 |  |  |
| `{"alpha": 100.0}` | 0.5962 |  |  |

## USD fold 2021 H 70 — base_lvol (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"cols": [57, 91]}` | 0.6818 | mean_daily_ic 0.7829, pooled_spearman 0.7202, topk_mean_y -2.7671, topk_mean_fwd 0.2200 | yes |

## USD fold 2021 H 70 — lgb_huber_lvol (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.7555 | mean_daily_ic 0.8818, pooled_spearman 0.8081, topk_mean_y -2.5809, topk_mean_fwd 0.0108 | yes |

## USD fold 2021 H 70 — ridge_lvol (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"alpha": 0.1}` | 0.6224 | mean_daily_ic 0.6354, pooled_spearman 0.6172, topk_mean_y -2.8452, topk_mean_fwd 0.3512 | yes |
| `{"alpha": 1.0}` | 0.6217 |  |  |
| `{"alpha": 10.0}` | 0.6187 |  |  |
| `{"alpha": 100.0}` | 0.6166 |  |  |

## USD fold 2021 H 120 — base_lvol (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"cols": [57, 91]}` | 0.6753 | mean_daily_ic 0.8034, pooled_spearman 0.7143, topk_mean_y -2.7973, topk_mean_fwd 0.0105 | yes |

## USD fold 2021 H 120 — lgb_huber_lvol (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.7277 | mean_daily_ic 0.8884, pooled_spearman 0.7724, topk_mean_y -2.5933, topk_mean_fwd -0.1030 | yes |

## USD fold 2021 H 120 — ridge_lvol (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"alpha": 0.1}` | 0.6261 | mean_daily_ic 0.6396, pooled_spearman 0.6041, topk_mean_y -2.8977, topk_mean_fwd 0.3190 | yes |
| `{"alpha": 1.0}` | 0.6257 |  |  |
| `{"alpha": 10.0}` | 0.6239 |  |  |
| `{"alpha": 100.0}` | 0.6227 |  |  |

## USD fold 2022 H 70 — base_lvol (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"cols": [57, 91]}` | 0.7858 | mean_daily_ic 0.8208, pooled_spearman 0.7372, topk_mean_y -2.5812, topk_mean_fwd -0.0481 | yes |

## USD fold 2022 H 70 — lgb_huber_lvol (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.8855 | mean_daily_ic 0.8992, pooled_spearman 0.8472, topk_mean_y -2.1003, topk_mean_fwd -0.0387 | yes |

## USD fold 2022 H 70 — ridge_lvol (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"alpha": 0.1}` | 0.6807 |  |  |
| `{"alpha": 1.0}` | 0.6808 |  |  |
| `{"alpha": 10.0}` | 0.6809 | mean_daily_ic 0.6113, pooled_spearman 0.5714, topk_mean_y -2.2168, topk_mean_fwd -0.1316 | yes |
| `{"alpha": 100.0}` | 0.6804 |  |  |

## USD fold 2022 H 120 — base_lvol (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"cols": [57, 91]}` | 0.8347 | mean_daily_ic 0.8404, pooled_spearman 0.7769, topk_mean_y -2.5711, topk_mean_fwd -0.0281 | yes |

## USD fold 2022 H 120 — lgb_huber_lvol (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.9054 | mean_daily_ic 0.9040, pooled_spearman 0.8572, topk_mean_y -2.0931, topk_mean_fwd 0.0057 | yes |

## USD fold 2022 H 120 — ridge_lvol (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"alpha": 0.1}` | 0.6982 |  |  |
| `{"alpha": 1.0}` | 0.6990 |  |  |
| `{"alpha": 10.0}` | 0.7015 |  |  |
| `{"alpha": 100.0}` | 0.7024 | mean_daily_ic 0.6175, pooled_spearman 0.5867, topk_mean_y -2.2011, topk_mean_fwd -0.1017 | yes |

## USD fold 2023 H 70 — base_lvol (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"cols": [57, 91]}` | 0.8343 | mean_daily_ic 0.7300, pooled_spearman 0.7013, topk_mean_y -2.0766, topk_mean_fwd 0.0781 | yes |

## USD fold 2023 H 70 — lgb_huber_lvol (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.9030 | mean_daily_ic 0.8575, pooled_spearman 0.8455, topk_mean_y -1.7539, topk_mean_fwd 0.0656 | yes |

## USD fold 2023 H 70 — ridge_lvol (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"alpha": 0.1}` | 0.6218 | mean_daily_ic 0.6035, pooled_spearman 0.5957, topk_mean_y -1.8061, topk_mean_fwd 0.0888 | yes |
| `{"alpha": 1.0}` | 0.6216 |  |  |
| `{"alpha": 10.0}` | 0.6208 |  |  |
| `{"alpha": 100.0}` | 0.6198 |  |  |

## USD fold 2023 H 120 — base_lvol (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"cols": [57, 91]}` | 0.8546 | mean_daily_ic 0.7629, pooled_spearman 0.7370, topk_mean_y -2.1594, topk_mean_fwd 0.2634 | yes |

## USD fold 2023 H 120 — lgb_huber_lvol (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.9112 | mean_daily_ic 0.8678, pooled_spearman 0.8556, topk_mean_y -1.8457, topk_mean_fwd 0.1540 | yes |

## USD fold 2023 H 120 — ridge_lvol (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"alpha": 0.1}` | 0.6200 | mean_daily_ic 0.6092, pooled_spearman 0.6028, topk_mean_y -1.9076, topk_mean_fwd 0.0691 | yes |
| `{"alpha": 1.0}` | 0.6199 |  |  |
| `{"alpha": 10.0}` | 0.6188 |  |  |
| `{"alpha": 100.0}` | 0.6176 |  |  |

## USD fold 2024 H 70 — base_lvol (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"cols": [57, 91]}` | 0.7391 | mean_daily_ic 0.7425, pooled_spearman 0.6973, topk_mean_y -2.5855, topk_mean_fwd 0.0045 | yes |

## USD fold 2024 H 70 — lgb_huber_lvol (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.8525 | mean_daily_ic 0.8646, pooled_spearman 0.8525, topk_mean_y -2.0179, topk_mean_fwd -0.0544 | yes |

## USD fold 2024 H 70 — ridge_lvol (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"alpha": 0.1}` | 0.6135 | mean_daily_ic 0.6066, pooled_spearman 0.6046, topk_mean_y -2.1643, topk_mean_fwd -0.0852 | yes |
| `{"alpha": 1.0}` | 0.6135 |  |  |
| `{"alpha": 10.0}` | 0.6132 |  |  |
| `{"alpha": 100.0}` | 0.6126 |  |  |

## USD fold 2024 H 120 — base_lvol (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"cols": [57, 91]}` | 0.7632 | mean_daily_ic 0.7713, pooled_spearman 0.7203, topk_mean_y -2.4859, topk_mean_fwd 0.0150 | yes |

## USD fold 2024 H 120 — lgb_huber_lvol (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.8560 | mean_daily_ic 0.8830, pooled_spearman 0.8582, topk_mean_y -1.8847, topk_mean_fwd -0.0779 | yes |

## USD fold 2024 H 120 — ridge_lvol (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"alpha": 0.1}` | 0.6269 | mean_daily_ic 0.6154, pooled_spearman 0.6065, topk_mean_y -2.0493, topk_mean_fwd -0.1274 | yes |
| `{"alpha": 1.0}` | 0.6269 |  |  |
| `{"alpha": 10.0}` | 0.6266 |  |  |
| `{"alpha": 100.0}` | 0.6259 |  |  |

## USD fold 2025 H 70 — base_lvol (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"cols": [57, 91]}` | 0.7508 | mean_daily_ic 0.7502, pooled_spearman 0.6504, topk_mean_y -3.0680, topk_mean_fwd 0.2373 | yes |

## USD fold 2025 H 70 — lgb_huber_lvol (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.8682 | mean_daily_ic 0.8591, pooled_spearman 0.7707, topk_mean_y -2.7180, topk_mean_fwd 0.2656 | yes |

## USD fold 2025 H 70 — ridge_lvol (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"alpha": 0.1}` | 0.6063 |  |  |
| `{"alpha": 1.0}` | 0.6066 |  |  |
| `{"alpha": 10.0}` | 0.6075 |  |  |
| `{"alpha": 100.0}` | 0.6080 | mean_daily_ic 0.5793, pooled_spearman 0.5391, topk_mean_y -2.9582, topk_mean_fwd 0.1398 | yes |

## USD fold 2025 H 120 — base_lvol (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"cols": [57, 91]}` | 0.7744 | mean_daily_ic 0.7758, pooled_spearman 0.6736, topk_mean_y -3.1270, topk_mean_fwd 0.4140 | yes |

## USD fold 2025 H 120 — lgb_huber_lvol (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.8804 | mean_daily_ic 0.8747, pooled_spearman 0.8164, topk_mean_y -2.7692, topk_mean_fwd 0.6616 | yes |

## USD fold 2025 H 120 — ridge_lvol (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"alpha": 0.1}` | 0.5833 |  |  |
| `{"alpha": 1.0}` | 0.5834 |  |  |
| `{"alpha": 10.0}` | 0.5839 |  |  |
| `{"alpha": 100.0}` | 0.5839 | mean_daily_ic 0.5916, pooled_spearman 0.5456, topk_mean_y -3.0098, topk_mean_fwd 0.2712 | yes |

## USD fold 2026 H 70 — base_lvol (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"cols": [57, 91]}` | 0.7490 | mean_daily_ic 0.7993, pooled_spearman 0.7715, topk_mean_y -2.9631, topk_mean_fwd 0.1622 | yes |

## USD fold 2026 H 70 — lgb_huber_lvol (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.8572 | mean_daily_ic 0.8899, pooled_spearman 0.8688, topk_mean_y -2.4215, topk_mean_fwd 0.0253 | yes |

## USD fold 2026 H 70 — ridge_lvol (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"alpha": 0.1}` | 0.5932 |  |  |
| `{"alpha": 1.0}` | 0.5932 | mean_daily_ic 0.6625, pooled_spearman 0.6359, topk_mean_y -2.5247, topk_mean_fwd 0.2270 | yes |
| `{"alpha": 10.0}` | 0.5932 |  |  |
| `{"alpha": 100.0}` | 0.5930 |  |  |

## USD fold 2026 H 120 — base_lvol (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"cols": [57, 91]}` | 0.7752 | mean_daily_ic 0.8011, pooled_spearman 0.7611, topk_mean_y -2.8855, topk_mean_fwd 0.2604 | yes |

## USD fold 2026 H 120 — lgb_huber_lvol (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.8737 | mean_daily_ic 0.8919, pooled_spearman 0.8700, topk_mean_y -2.5575, topk_mean_fwd 0.1457 | yes |

## USD fold 2026 H 120 — ridge_lvol (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"alpha": 0.1}` | 0.6333 | mean_daily_ic 0.6527, pooled_spearman 0.6207, topk_mean_y -2.4607, topk_mean_fwd 0.2263 | yes |
| `{"alpha": 1.0}` | 0.6333 |  |  |
| `{"alpha": 10.0}` | 0.6328 |  |  |
| `{"alpha": 100.0}` | 0.6318 |  |  |

