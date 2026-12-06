# P2-ML tune summary — 2026_12_05

Source: `reports/p2ml_wf_cad_2026_12_04.jsonl`

## CAD fold 2017 H 70 — lgb_huber_vnr (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.0947 | mean_daily_ic 0.1522, pooled_spearman 0.1447, topk_mean_y 3.3257, topk_mean_fwd 0.0263 | yes |

## CAD fold 2017 H 70 — lgb_xs (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | -0.1406 | mean_daily_ic 0.1369, pooled_spearman 0.1368, topk_mean_y 0.5674, topk_mean_fwd 0.0390 | yes |

## CAD fold 2017 H 70 — xgb_rvol (select pr_auc)

| config | val pr_auc | test (selected only) | selected |
|---|---|---|---|
| `{"max_depth": 3}` | 0.3743 |  |  |
| `{"max_depth": 5}` | 0.3808 | pr_auc 0.2934, auc 0.8216, logloss 0.1940, prior_logloss 0.2430, test_rate 0.0648, train_rate 0.0859, top_decile_precision 0.2784, top_decile_lift 4.2973, topk_mean_y 0.6364, topk_mean_fwd 0.1032 | yes |

## CAD fold 2017 H 70 — xgb_volreg (select pr_auc)

| config | val pr_auc | test (selected only) | selected |
|---|---|---|---|
| `{"max_depth": 3}` | 0.3922 |  |  |
| `{"max_depth": 5}` | 0.4008 | pr_auc 0.4683, auc 0.6710, logloss 0.6082, prior_logloss 0.6327, test_rate 0.3147, train_rate 0.3822, top_decile_precision 0.5569, top_decile_lift 1.7698, topk_mean_y 0.6162, topk_mean_fwd 0.0291 | yes |

## CAD fold 2017 H 120 — lgb_huber_vnr (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.0525 | mean_daily_ic 0.1734, pooled_spearman 0.1657, topk_mean_y 2.6960, topk_mean_fwd 0.0709 | yes |

## CAD fold 2017 H 120 — lgb_xs (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | -0.1368 | mean_daily_ic 0.1364, pooled_spearman 0.1336, topk_mean_y 0.5391, topk_mean_fwd 0.0289 | yes |

## CAD fold 2017 H 120 — xgb_rvol (select pr_auc)

| config | val pr_auc | test (selected only) | selected |
|---|---|---|---|
| `{"max_depth": 3}` | 0.4225 |  |  |
| `{"max_depth": 5}` | 0.4235 | pr_auc 0.3293, auc 0.8290, logloss 0.2024, prior_logloss 0.2592, test_rate 0.0702, train_rate 0.0985, top_decile_precision 0.3160, top_decile_lift 4.4984, topk_mean_y 0.6818, topk_mean_fwd 0.0992 | yes |

## CAD fold 2017 H 120 — xgb_volreg (select pr_auc)

| config | val pr_auc | test (selected only) | selected |
|---|---|---|---|
| `{"max_depth": 3}` | 0.2635 |  |  |
| `{"max_depth": 5}` | 0.2765 | pr_auc 0.4720, auc 0.6629, logloss 0.6228, prior_logloss 0.6406, test_rate 0.3235, train_rate 0.3956, top_decile_precision 0.5665, top_decile_lift 1.7513, topk_mean_y 0.5808, topk_mean_fwd 0.0112 | yes |

## CAD fold 2018 H 70 — lgb_huber_vnr (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.2620 | mean_daily_ic 0.0891, pooled_spearman 0.0005, topk_mean_y -3.5806, topk_mean_fwd -0.0124 | yes |

## CAD fold 2018 H 70 — lgb_xs (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.1953 | mean_daily_ic 0.0951, pooled_spearman 0.0962, topk_mean_y 0.4470, topk_mean_fwd -0.0696 | yes |

## CAD fold 2018 H 70 — xgb_rvol (select pr_auc)

| config | val pr_auc | test (selected only) | selected |
|---|---|---|---|
| `{"max_depth": 3}` | 0.2489 |  |  |
| `{"max_depth": 5}` | 0.2531 | pr_auc 0.2564, auc 0.8181, logloss 0.2039, prior_logloss 0.2505, test_rate 0.0679, train_rate 0.0863, top_decile_precision 0.2768, top_decile_lift 4.0758, topk_mean_y 0.5327, topk_mean_fwd 0.0325 | yes |

## CAD fold 2018 H 70 — xgb_volreg (select pr_auc)

| config | val pr_auc | test (selected only) | selected |
|---|---|---|---|
| `{"max_depth": 3}` | 0.4076 |  |  |
| `{"max_depth": 5}` | 0.4240 | pr_auc 0.6911, auc 0.6904, logloss 0.6561, prior_logloss 0.7357, test_rate 0.5145, train_rate 0.3703, top_decile_precision 0.7836, top_decile_lift 1.5231, topk_mean_y 0.9246, topk_mean_fwd 0.0429 | yes |

## CAD fold 2018 H 120 — lgb_huber_vnr (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.2984 | mean_daily_ic 0.1750, pooled_spearman 0.0590, topk_mean_y 0.0819, topk_mean_fwd 0.0084 | yes |

## CAD fold 2018 H 120 — lgb_xs (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.2545 | mean_daily_ic 0.1638, pooled_spearman 0.1643, topk_mean_y 0.4465, topk_mean_fwd -0.0655 | yes |

## CAD fold 2018 H 120 — xgb_rvol (select pr_auc)

| config | val pr_auc | test (selected only) | selected |
|---|---|---|---|
| `{"max_depth": 3}` | 0.2343 |  |  |
| `{"max_depth": 5}` | 0.2484 | pr_auc 0.3066, auc 0.8289, logloss 0.2308, prior_logloss 0.2895, test_rate 0.0838, train_rate 0.1001, top_decile_precision 0.3362, top_decile_lift 4.0117, topk_mean_y 0.5126, topk_mean_fwd -0.0063 | yes |

## CAD fold 2018 H 120 — xgb_volreg (select pr_auc)

| config | val pr_auc | test (selected only) | selected |
|---|---|---|---|
| `{"max_depth": 3}` | 0.3884 |  |  |
| `{"max_depth": 5}` | 0.4024 | pr_auc 0.6790, auc 0.6359, logloss 0.6983, prior_logloss 0.7415, test_rate 0.5573, train_rate 0.3929, top_decile_precision 0.7680, top_decile_lift 1.3780, topk_mean_y 0.8995, topk_mean_fwd 0.0522 | yes |

## CAD fold 2019 H 70 — lgb_huber_vnr (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.0319 | mean_daily_ic 0.1811, pooled_spearman 0.1459, topk_mean_y 0.4219, topk_mean_fwd 0.0093 | yes |

## CAD fold 2019 H 70 — lgb_xs (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.1002 | mean_daily_ic 0.1419, pooled_spearman 0.1420, topk_mean_y 0.4869, topk_mean_fwd -0.0204 | yes |

## CAD fold 2019 H 70 — xgb_rvol (select pr_auc)

| config | val pr_auc | test (selected only) | selected |
|---|---|---|---|
| `{"max_depth": 3}` | 0.2290 | pr_auc 0.3144, auc 0.8016, logloss 0.2222, prior_logloss 0.2694, test_rate 0.0761, train_rate 0.0831, top_decile_precision 0.3140, top_decile_lift 4.1267, topk_mean_y 0.6734, topk_mean_fwd 0.0230 | yes |
| `{"max_depth": 5}` | 0.2279 |  |  |

## CAD fold 2019 H 70 — xgb_volreg (select pr_auc)

| config | val pr_auc | test (selected only) | selected |
|---|---|---|---|
| `{"max_depth": 3}` | 0.6559 |  |  |
| `{"max_depth": 5}` | 0.6586 | pr_auc 0.5482, auc 0.6790, logloss 0.6275, prior_logloss 0.6673, test_rate 0.3839, train_rate 0.3583, top_decile_precision 0.6456, top_decile_lift 1.6818, topk_mean_y 0.6181, topk_mean_fwd 0.0564 | yes |

## CAD fold 2019 H 120 — lgb_huber_vnr (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.1231 | mean_daily_ic 0.0815, pooled_spearman 0.0531, topk_mean_y 4.1095, topk_mean_fwd 0.0008 | yes |

## CAD fold 2019 H 120 — lgb_xs (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.1828 | mean_daily_ic 0.1154, pooled_spearman 0.1133, topk_mean_y 0.4749, topk_mean_fwd -0.0505 | yes |

## CAD fold 2019 H 120 — xgb_rvol (select pr_auc)

| config | val pr_auc | test (selected only) | selected |
|---|---|---|---|
| `{"max_depth": 3}` | 0.2508 | pr_auc 0.3588, auc 0.7729, logloss 0.3153, prior_logloss 0.3604, test_rate 0.1157, train_rate 0.0954, top_decile_precision 0.3993, top_decile_lift 3.4522, topk_mean_y 0.7688, topk_mean_fwd -0.0044 | yes |
| `{"max_depth": 5}` | 0.2458 |  |  |

## CAD fold 2019 H 120 — xgb_volreg (select pr_auc)

| config | val pr_auc | test (selected only) | selected |
|---|---|---|---|
| `{"max_depth": 3}` | 0.6092 | pr_auc 0.6646, auc 0.6835, logloss 0.7079, prior_logloss 0.7345, test_rate 0.5159, train_rate 0.3734, top_decile_precision 0.7257, top_decile_lift 1.4065, topk_mean_y 0.5980, topk_mean_fwd -0.0189 | yes |
| `{"max_depth": 5}` | 0.6039 |  |  |

## CAD fold 2020 H 70 — lgb_huber_vnr (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.2595 | mean_daily_ic -0.0352, pooled_spearman -0.0828, topk_mean_y -4.6179, topk_mean_fwd -0.0029 | yes |

## CAD fold 2020 H 70 — lgb_xs (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.1498 | mean_daily_ic -0.0545, pooled_spearman -0.0478, topk_mean_y 0.5364, topk_mean_fwd 0.1901 | yes |

## CAD fold 2020 H 70 — xgb_rvol (select pr_auc)

| config | val pr_auc | test (selected only) | selected |
|---|---|---|---|
| `{"max_depth": 3}` | 0.3790 |  |  |
| `{"max_depth": 5}` | 0.3809 | pr_auc 0.2913, auc 0.6925, logloss 0.3903, prior_logloss 0.3864, test_rate 0.1245, train_rate 0.0818, top_decile_precision 0.3528, top_decile_lift 2.8336, topk_mean_y 0.6600, topk_mean_fwd 0.2026 | yes |

## CAD fold 2020 H 70 — xgb_volreg (select pr_auc)

| config | val pr_auc | test (selected only) | selected |
|---|---|---|---|
| `{"max_depth": 3}` | 0.5341 |  |  |
| `{"max_depth": 5}` | 0.5420 | pr_auc 0.7342, auc 0.8361, logloss 0.4706, prior_logloss 0.6410, test_rate 0.3365, train_rate 0.3692, top_decile_precision 0.8809, top_decile_lift 2.6181, topk_mean_y 0.6700, topk_mean_fwd 0.1252 | yes |

## CAD fold 2020 H 120 — lgb_huber_vnr (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.2645 | mean_daily_ic 0.0125, pooled_spearman 0.0185, topk_mean_y 5.3859, topk_mean_fwd 0.2379 | yes |

## CAD fold 2020 H 120 — lgb_xs (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.1363 | mean_daily_ic 0.0127, pooled_spearman 0.0141, topk_mean_y 0.5940, topk_mean_fwd 0.4624 | yes |

## CAD fold 2020 H 120 — xgb_rvol (select pr_auc)

| config | val pr_auc | test (selected only) | selected |
|---|---|---|---|
| `{"max_depth": 3}` | 0.4167 | pr_auc 0.3947, auc 0.7678, logloss 0.3367, prior_logloss 0.3776, test_rate 0.1231, train_rate 0.0938, top_decile_precision 0.4351, top_decile_lift 3.5353, topk_mean_y 0.8650, topk_mean_fwd 0.6372 | yes |
| `{"max_depth": 5}` | 0.4121 |  |  |

## CAD fold 2020 H 120 — xgb_volreg (select pr_auc)

| config | val pr_auc | test (selected only) | selected |
|---|---|---|---|
| `{"max_depth": 3}` | 0.4423 |  |  |
| `{"max_depth": 5}` | 0.4642 | pr_auc 0.7134, auc 0.8367, logloss 0.4547, prior_logloss 0.6306, test_rate 0.3113, train_rate 0.3807, top_decile_precision 0.8533, top_decile_lift 2.7411, topk_mean_y 0.5200, topk_mean_fwd 0.2593 | yes |

## CAD fold 2021 H 70 — lgb_huber_vnr (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | -0.1242 | mean_daily_ic 0.1374, pooled_spearman 0.1117, topk_mean_y 7.4339, topk_mean_fwd 0.1143 | yes |

## CAD fold 2021 H 70 — lgb_xs (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | -0.0350 | mean_daily_ic -0.0028, pooled_spearman -0.0004, topk_mean_y 0.5615, topk_mean_fwd 0.1513 | yes |

## CAD fold 2021 H 70 — xgb_rvol (select pr_auc)

| config | val pr_auc | test (selected only) | selected |
|---|---|---|---|
| `{"max_depth": 3}` | 0.1965 |  |  |
| `{"max_depth": 5}` | 0.2172 | pr_auc 0.2617, auc 0.8447, logloss 0.1833, prior_logloss 0.2029, test_rate 0.0490, train_rate 0.0799, top_decile_precision 0.2335, top_decile_lift 4.7686, topk_mean_y 0.5678, topk_mean_fwd 0.1713 | yes |

## CAD fold 2021 H 70 — xgb_volreg (select pr_auc)

| config | val pr_auc | test (selected only) | selected |
|---|---|---|---|
| `{"max_depth": 3}` | 0.8103 |  |  |
| `{"max_depth": 5}` | 0.8234 | pr_auc 0.5319, auc 0.7139, logloss 0.5704, prior_logloss 0.6351, test_rate 0.3237, train_rate 0.3737, top_decile_precision 0.6481, top_decile_lift 2.0021, topk_mean_y 0.6432, topk_mean_fwd 0.0460 | yes |

## CAD fold 2021 H 120 — lgb_huber_vnr (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | -0.2050 | mean_daily_ic 0.1475, pooled_spearman 0.1128, topk_mean_y 16.5419, topk_mean_fwd 0.1561 | yes |

## CAD fold 2021 H 120 — lgb_xs (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | -0.0888 | mean_daily_ic -0.0033, pooled_spearman -0.0050, topk_mean_y 0.4345, topk_mean_fwd 0.0172 | yes |

## CAD fold 2021 H 120 — xgb_rvol (select pr_auc)

| config | val pr_auc | test (selected only) | selected |
|---|---|---|---|
| `{"max_depth": 3}` | 0.2748 |  |  |
| `{"max_depth": 5}` | 0.3051 | pr_auc 0.3022, auc 0.8473, logloss 0.1941, prior_logloss 0.2302, test_rate 0.0583, train_rate 0.0928, top_decile_precision 0.2713, top_decile_lift 4.6554, topk_mean_y 0.6834, topk_mean_fwd 0.3341 | yes |

## CAD fold 2021 H 120 — xgb_volreg (select pr_auc)

| config | val pr_auc | test (selected only) | selected |
|---|---|---|---|
| `{"max_depth": 3}` | 0.8413 |  |  |
| `{"max_depth": 5}` | 0.8455 | pr_auc 0.6045, auc 0.7302, logloss 0.5770, prior_logloss 0.6562, test_rate 0.3623, train_rate 0.3881, top_decile_precision 0.7372, top_decile_lift 2.0346, topk_mean_y 0.7588, topk_mean_fwd 0.0456 | yes |

## CAD fold 2022 H 70 — lgb_huber_vnr (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.2138 | mean_daily_ic -0.0508, pooled_spearman -0.0736, topk_mean_y -3.3990, topk_mean_fwd -0.0135 | yes |

## CAD fold 2022 H 70 — lgb_xs (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.0269 | mean_daily_ic 0.0102, pooled_spearman 0.0132, topk_mean_y 0.6301, topk_mean_fwd 0.6485 | yes |

## CAD fold 2022 H 70 — xgb_rvol (select pr_auc)

| config | val pr_auc | test (selected only) | selected |
|---|---|---|---|
| `{"max_depth": 3}` | 0.2945 | pr_auc 0.2495, auc 0.8575, logloss 0.1466, prior_logloss 0.1923, test_rate 0.0437, train_rate 0.0846, top_decile_precision 0.2226, top_decile_lift 5.0998, topk_mean_y 0.4596, topk_mean_fwd 0.0156 | yes |
| `{"max_depth": 5}` | 0.2929 |  |  |

## CAD fold 2022 H 70 — xgb_volreg (select pr_auc)

| config | val pr_auc | test (selected only) | selected |
|---|---|---|---|
| `{"max_depth": 3}` | 0.3217 |  |  |
| `{"max_depth": 5}` | 0.3230 | pr_auc 0.6140, auc 0.6693, logloss 0.6640, prior_logloss 0.7047, test_rate 0.4610, train_rate 0.3773, top_decile_precision 0.6972, top_decile_lift 1.5125, topk_mean_y 0.8131, topk_mean_fwd -0.0051 | yes |

## CAD fold 2022 H 120 — lgb_huber_vnr (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.3227 | mean_daily_ic -0.0612, pooled_spearman -0.0899, topk_mean_y 1.4432, topk_mean_fwd 0.1545 | yes |

## CAD fold 2022 H 120 — lgb_xs (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.1183 | mean_daily_ic 0.0040, pooled_spearman 0.0071, topk_mean_y 0.4549, topk_mean_fwd 0.5630 | yes |

## CAD fold 2022 H 120 — xgb_rvol (select pr_auc)

| config | val pr_auc | test (selected only) | selected |
|---|---|---|---|
| `{"max_depth": 3}` | 0.2788 |  |  |
| `{"max_depth": 5}` | 0.2808 | pr_auc 0.2848, auc 0.8632, logloss 0.1534, prior_logloss 0.2081, test_rate 0.0472, train_rate 0.0983, top_decile_precision 0.2524, top_decile_lift 5.3463, topk_mean_y 0.5505, topk_mean_fwd 0.0409 | yes |

## CAD fold 2022 H 120 — xgb_volreg (select pr_auc)

| config | val pr_auc | test (selected only) | selected |
|---|---|---|---|
| `{"max_depth": 3}` | 0.1686 |  |  |
| `{"max_depth": 5}` | 0.1867 | pr_auc 0.5988, auc 0.6893, logloss 0.6389, prior_logloss 0.6892, test_rate 0.4443, train_rate 0.4108, top_decile_precision 0.6499, top_decile_lift 1.4627, topk_mean_y 0.6212, topk_mean_fwd 0.0553 | yes |

## CAD fold 2023 H 70 — lgb_huber_vnr (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | -0.0413 | mean_daily_ic 0.0519, pooled_spearman 0.0193, topk_mean_y 8.3458, topk_mean_fwd 0.0794 | yes |

## CAD fold 2023 H 70 — lgb_xs (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.0882 | mean_daily_ic 0.0542, pooled_spearman 0.0497, topk_mean_y 0.4284, topk_mean_fwd -0.0113 | yes |

## CAD fold 2023 H 70 — xgb_rvol (select pr_auc)

| config | val pr_auc | test (selected only) | selected |
|---|---|---|---|
| `{"max_depth": 3}` | 0.2384 |  |  |
| `{"max_depth": 5}` | 0.2435 | pr_auc 0.2974, auc 0.8574, logloss 0.1567, prior_logloss 0.2067, test_rate 0.0500, train_rate 0.0826, top_decile_precision 0.2600, top_decile_lift 5.1956, topk_mean_y 0.6465, topk_mean_fwd 0.0858 | yes |

## CAD fold 2023 H 70 — xgb_volreg (select pr_auc)

| config | val pr_auc | test (selected only) | selected |
|---|---|---|---|
| `{"max_depth": 3}` | 0.6928 |  |  |
| `{"max_depth": 5}` | 0.6999 | pr_auc 0.4753, auc 0.6699, logloss 0.5827, prior_logloss 0.6232, test_rate 0.3057, train_rate 0.3640, top_decile_precision 0.5729, top_decile_lift 1.8742, topk_mean_y 0.6515, topk_mean_fwd 0.0436 | yes |

## CAD fold 2023 H 120 — lgb_huber_vnr (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | -0.0517 | mean_daily_ic 0.0393, pooled_spearman 0.0126, topk_mean_y 11.9929, topk_mean_fwd 0.1038 | yes |

## CAD fold 2023 H 120 — lgb_xs (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.1579 | mean_daily_ic 0.0253, pooled_spearman 0.0265, topk_mean_y 0.5419, topk_mean_fwd 0.0540 | yes |

## CAD fold 2023 H 120 — xgb_rvol (select pr_auc)

| config | val pr_auc | test (selected only) | selected |
|---|---|---|---|
| `{"max_depth": 3}` | 0.2772 |  |  |
| `{"max_depth": 5}` | 0.2910 | pr_auc 0.3619, auc 0.8671, logloss 0.1776, prior_logloss 0.2405, test_rate 0.0622, train_rate 0.0960, top_decile_precision 0.3208, top_decile_lift 5.1547, topk_mean_y 0.6768, topk_mean_fwd 0.1847 | yes |

## CAD fold 2023 H 120 — xgb_volreg (select pr_auc)

| config | val pr_auc | test (selected only) | selected |
|---|---|---|---|
| `{"max_depth": 3}` | 0.7648 |  |  |
| `{"max_depth": 5}` | 0.7745 | pr_auc 0.4807, auc 0.6824, logloss 0.5915, prior_logloss 0.6358, test_rate 0.3189, train_rate 0.3861, top_decile_precision 0.5644, top_decile_lift 1.7699, topk_mean_y 0.6010, topk_mean_fwd 0.0543 | yes |

## CAD fold 2024 H 70 — lgb_huber_vnr (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | -0.0296 | mean_daily_ic 0.1172, pooled_spearman 0.1159, topk_mean_y 10.8365, topk_mean_fwd 0.0460 | yes |

## CAD fold 2024 H 70 — lgb_xs (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.0387 | mean_daily_ic 0.0300, pooled_spearman 0.0300, topk_mean_y 0.6626, topk_mean_fwd 0.3842 | yes |

## CAD fold 2024 H 70 — xgb_rvol (select pr_auc)

| config | val pr_auc | test (selected only) | selected |
|---|---|---|---|
| `{"max_depth": 3}` | 0.2781 |  |  |
| `{"max_depth": 5}` | 0.2845 | pr_auc 0.2957, auc 0.8500, logloss 0.1601, prior_logloss 0.2093, test_rate 0.0517, train_rate 0.0790, top_decile_precision 0.2479, top_decile_lift 4.7933, topk_mean_y 0.7200, topk_mean_fwd 0.2682 | yes |

## CAD fold 2024 H 70 — xgb_volreg (select pr_auc)

| config | val pr_auc | test (selected only) | selected |
|---|---|---|---|
| `{"max_depth": 3}` | 0.3634 |  |  |
| `{"max_depth": 5}` | 0.3669 | pr_auc 0.5141, auc 0.6450, logloss 0.6343, prior_logloss 0.6652, test_rate 0.3824, train_rate 0.3829, top_decile_precision 0.5935, top_decile_lift 1.5519, topk_mean_y 0.7050, topk_mean_fwd 0.0096 | yes |

## CAD fold 2024 H 120 — lgb_huber_vnr (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | -0.0597 | mean_daily_ic 0.1832, pooled_spearman 0.1732, topk_mean_y 16.1791, topk_mean_fwd 0.0927 | yes |

## CAD fold 2024 H 120 — lgb_xs (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | -0.0007 | mean_daily_ic 0.0675, pooled_spearman 0.0684, topk_mean_y 0.6700, topk_mean_fwd 0.3160 | yes |

## CAD fold 2024 H 120 — xgb_rvol (select pr_auc)

| config | val pr_auc | test (selected only) | selected |
|---|---|---|---|
| `{"max_depth": 3}` | 0.2962 |  |  |
| `{"max_depth": 5}` | 0.3083 | pr_auc 0.3439, auc 0.8559, logloss 0.1833, prior_logloss 0.2439, test_rate 0.0643, train_rate 0.0922, top_decile_precision 0.3078, top_decile_lift 4.7842, topk_mean_y 0.7750, topk_mean_fwd 0.3909 | yes |

## CAD fold 2024 H 120 — xgb_volreg (select pr_auc)

| config | val pr_auc | test (selected only) | selected |
|---|---|---|---|
| `{"max_depth": 3}` | 0.2927 |  |  |
| `{"max_depth": 5}` | 0.3057 | pr_auc 0.6059, auc 0.6469, logloss 0.6612, prior_logloss 0.6986, test_rate 0.4697, train_rate 0.4101, top_decile_precision 0.6925, top_decile_lift 1.4745, topk_mean_y 0.8550, topk_mean_fwd 0.0937 | yes |

## CAD fold 2025 H 70 — lgb_huber_vnr (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.1537 | mean_daily_ic -0.0042, pooled_spearman -0.0047, topk_mean_y 12.9449, topk_mean_fwd 0.1111 | yes |

## CAD fold 2025 H 70 — lgb_xs (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.0219 | mean_daily_ic -0.1035, pooled_spearman -0.0993, topk_mean_y 0.6138, topk_mean_fwd 0.6643 | yes |

## CAD fold 2025 H 70 — xgb_rvol (select pr_auc)

| config | val pr_auc | test (selected only) | selected |
|---|---|---|---|
| `{"max_depth": 3}` | 0.3278 |  |  |
| `{"max_depth": 5}` | 0.3371 | pr_auc 0.3191, auc 0.8256, logloss 0.2060, prior_logloss 0.2516, test_rate 0.0691, train_rate 0.0767, top_decile_precision 0.3059, top_decile_lift 4.4292, topk_mean_y 0.6884, topk_mean_fwd 0.4776 | yes |

## CAD fold 2025 H 70 — xgb_volreg (select pr_auc)

| config | val pr_auc | test (selected only) | selected |
|---|---|---|---|
| `{"max_depth": 3}` | 0.4886 |  |  |
| `{"max_depth": 5}` | 0.4894 | pr_auc 0.6722, auc 0.7394, logloss 0.6256, prior_logloss 0.7128, test_rate 0.4710, train_rate 0.3697, top_decile_precision 0.7331, top_decile_lift 1.5565, topk_mean_y 0.6985, topk_mean_fwd 0.0751 | yes |

## CAD fold 2025 H 120 — lgb_huber_vnr (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.2334 | mean_daily_ic 0.0126, pooled_spearman 0.0224, topk_mean_y 13.1476, topk_mean_fwd 0.0658 | yes |

## CAD fold 2025 H 120 — lgb_xs (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.0488 | mean_daily_ic -0.1193, pooled_spearman -0.1111, topk_mean_y 0.4012, topk_mean_fwd 0.2009 | yes |

## CAD fold 2025 H 120 — xgb_rvol (select pr_auc)

| config | val pr_auc | test (selected only) | selected |
|---|---|---|---|
| `{"max_depth": 3}` | 0.3237 |  |  |
| `{"max_depth": 5}` | 0.3304 | pr_auc 0.3879, auc 0.8302, logloss 0.2616, prior_logloss 0.3135, test_rate 0.0947, train_rate 0.0893, top_decile_precision 0.4021, top_decile_lift 4.2447, topk_mean_y 0.7638, topk_mean_fwd 0.5923 | yes |

## CAD fold 2025 H 120 — xgb_volreg (select pr_auc)

| config | val pr_auc | test (selected only) | selected |
|---|---|---|---|
| `{"max_depth": 3}` | 0.5179 | pr_auc 0.6757, auc 0.7243, logloss 0.6312, prior_logloss 0.7102, test_rate 0.4829, train_rate 0.3904, top_decile_precision 0.7413, top_decile_lift 1.5349, topk_mean_y 0.7789, topk_mean_fwd 0.0962 | yes |
| `{"max_depth": 5}` | 0.5136 |  |  |

## CAD fold 2026 H 70 — lgb_huber_vnr (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | -0.0356 | mean_daily_ic 0.0449, pooled_spearman 0.0591, topk_mean_y 4.7160, topk_mean_fwd 0.0169 | yes |

## CAD fold 2026 H 70 — lgb_xs (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | -0.0744 | mean_daily_ic 0.0321, pooled_spearman 0.0290, topk_mean_y 0.4266, topk_mean_fwd 0.0216 | yes |

## CAD fold 2026 H 70 — xgb_rvol (select pr_auc)

| config | val pr_auc | test (selected only) | selected |
|---|---|---|---|
| `{"max_depth": 3}` | 0.3243 | pr_auc 0.2609, auc 0.8016, logloss 0.1907, prior_logloss 0.2242, test_rate 0.0582, train_rate 0.0750, top_decile_precision 0.2419, top_decile_lift 4.1573, topk_mean_y 0.6475, topk_mean_fwd 0.0758 | yes |
| `{"max_depth": 5}` | 0.3240 |  |  |

## CAD fold 2026 H 70 — xgb_volreg (select pr_auc)

| config | val pr_auc | test (selected only) | selected |
|---|---|---|---|
| `{"max_depth": 3}` | 0.6242 |  |  |
| `{"max_depth": 5}` | 0.6363 | pr_auc 0.6803, auc 0.7208, logloss 0.6249, prior_logloss 0.7102, test_rate 0.4673, train_rate 0.3713, top_decile_precision 0.7859, top_decile_lift 1.6819, topk_mean_y 0.8525, topk_mean_fwd 0.0974 | yes |

## CAD fold 2026 H 120 — lgb_huber_vnr (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | -0.0640 | mean_daily_ic 0.1732, pooled_spearman 0.1755, topk_mean_y -18.7694, topk_mean_fwd -0.1476 | yes |

## CAD fold 2026 H 120 — lgb_xs (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | -0.2118 | mean_daily_ic 0.0987, pooled_spearman 0.0946, topk_mean_y 0.4421, topk_mean_fwd 0.0351 | yes |

## CAD fold 2026 H 120 — xgb_rvol (select pr_auc)

| config | val pr_auc | test (selected only) | selected |
|---|---|---|---|
| `{"max_depth": 3}` | 0.3504 |  |  |
| `{"max_depth": 5}` | 0.3552 | pr_auc 0.3595, auc 0.8329, logloss 0.2219, prior_logloss 0.2660, test_rate 0.0744, train_rate 0.0873, top_decile_precision 0.3354, top_decile_lift 4.5074, topk_mean_y 0.7470, topk_mean_fwd -0.0106 | yes |

## CAD fold 2026 H 120 — xgb_volreg (select pr_auc)

| config | val pr_auc | test (selected only) | selected |
|---|---|---|---|
| `{"max_depth": 3}` | 0.5931 |  |  |
| `{"max_depth": 5}` | 0.6074 | pr_auc 0.7486, auc 0.7080, logloss 0.6447, prior_logloss 0.7491, test_rate 0.5725, train_rate 0.3918, top_decile_precision 0.8418, top_decile_lift 1.4703, topk_mean_y 0.9518, topk_mean_fwd 0.1783 | yes |

## Controls (validation only, never selected)

- CAD fold 2017 H 70 control_ridge_mutant {"alpha": 1.0} val {"mean_daily_ic": 0.9994417227433632, "n_days": 181, "pooled_spearman": 0.9996559313012523, "topk_mean_y": 72.60239066017999, "topk_mean_fwd": 1.5849235276174214, "n_picks": 144}
- CAD fold 2017 H 70 control_ridge_shuffled {"alpha": 1.0} val {"mean_daily_ic": 0.0005936071898023571, "n_days": 181, "pooled_spearman": -0.013083103059569872, "topk_mean_y": 3.13872775544102, "topk_mean_fwd": 0.2530237223901268, "n_picks": 144}
- CAD fold 2017 H 120 control_ridge_mutant {"alpha": 1.0} val {"mean_daily_ic": 0.9992809371371236, "n_days": 131, "pooled_spearman": 0.9994862815498821, "topk_mean_y": 100.91823277106651, "topk_mean_fwd": 3.7250426549177904, "n_picks": 104}
- CAD fold 2017 H 120 control_ridge_shuffled {"alpha": 1.0} val {"mean_daily_ic": 0.008771754154934017, "n_days": 131, "pooled_spearman": -0.041882257688613096, "topk_mean_y": 6.991451947699086, "topk_mean_fwd": 0.612696783854447, "n_picks": 104}
- CAD fold 2018 H 70 control_ridge_mutant {"alpha": 1.0} val {"mean_daily_ic": 0.9995639866001189, "n_days": 180, "pooled_spearman": 0.9997093454682386, "topk_mean_y": 61.37274020535129, "topk_mean_fwd": 1.2094125716419486, "n_picks": 143}
- CAD fold 2018 H 70 control_ridge_shuffled {"alpha": 1.0} val {"mean_daily_ic": -0.008306770885532225, "n_days": 180, "pooled_spearman": 0.011228298680409905, "topk_mean_y": 1.0874526704420577, "topk_mean_fwd": -0.019274651738440528, "n_picks": 143}
- CAD fold 2018 H 120 control_ridge_mutant {"alpha": 1.0} val {"mean_daily_ic": 0.9992516562194912, "n_days": 130, "pooled_spearman": 0.9994602393694137, "topk_mean_y": 75.8401308893, "topk_mean_fwd": 1.25443790505812, "n_picks": 103}
- CAD fold 2018 H 120 control_ridge_shuffled {"alpha": 1.0} val {"mean_daily_ic": 0.0580143855491977, "n_days": 130, "pooled_spearman": 0.05458081534195645, "topk_mean_y": 4.827552173377096, "topk_mean_fwd": 0.045743157180889116, "n_picks": 103}
- CAD fold 2019 H 70 control_ridge_mutant {"alpha": 1.0} val {"mean_daily_ic": 0.999454845410152, "n_days": 181, "pooled_spearman": 0.9996566589400869, "topk_mean_y": 41.83002210987939, "topk_mean_fwd": 0.9866153063356049, "n_picks": 144}
- CAD fold 2019 H 70 control_ridge_shuffled {"alpha": 1.0} val {"mean_daily_ic": -0.024270834850294683, "n_days": 181, "pooled_spearman": -0.053014712715945246, "topk_mean_y": -0.9181084373138018, "topk_mean_fwd": -0.08966075974684726, "n_picks": 144}
- CAD fold 2019 H 120 control_ridge_mutant {"alpha": 1.0} val {"mean_daily_ic": 0.9992038060183026, "n_days": 131, "pooled_spearman": 0.9994399829986981, "topk_mean_y": 54.9430256990286, "topk_mean_fwd": 1.1933094538175142, "n_picks": 104}
- CAD fold 2019 H 120 control_ridge_shuffled {"alpha": 1.0} val {"mean_daily_ic": -0.04259929042207723, "n_days": 131, "pooled_spearman": -0.0134582272185356, "topk_mean_y": 1.9245372297099004, "topk_mean_fwd": -0.015612926893831732, "n_picks": 104}
- CAD fold 2020 H 70 control_ridge_mutant {"alpha": 1.0} val {"mean_daily_ic": 0.9995049358758563, "n_days": 181, "pooled_spearman": 0.9996468909306973, "topk_mean_y": 53.09025218751695, "topk_mean_fwd": 0.8085162031153837, "n_picks": 144}
- CAD fold 2020 H 70 control_ridge_shuffled {"alpha": 1.0} val {"mean_daily_ic": 0.030757697217898002, "n_days": 181, "pooled_spearman": 0.042238209779282505, "topk_mean_y": 1.6270223061243694, "topk_mean_fwd": 0.05805265662386066, "n_picks": 144}
- CAD fold 2020 H 120 control_ridge_mutant {"alpha": 1.0} val {"mean_daily_ic": 0.9993268494992037, "n_days": 131, "pooled_spearman": 0.999463686447306, "topk_mean_y": 63.76983180412879, "topk_mean_fwd": 1.120003483329828, "n_picks": 104}
- CAD fold 2020 H 120 control_ridge_shuffled {"alpha": 1.0} val {"mean_daily_ic": 0.007706889889349785, "n_days": 131, "pooled_spearman": 0.011269745756253774, "topk_mean_y": 3.7951844570656807, "topk_mean_fwd": 0.06662320783988644, "n_picks": 104}
- CAD fold 2021 H 70 control_ridge_mutant {"alpha": 1.0} val {"mean_daily_ic": 0.9994378357400036, "n_days": 182, "pooled_spearman": 0.9996346859721161, "topk_mean_y": 57.466992139816284, "topk_mean_fwd": 2.3464648947119713, "n_picks": 144}
- CAD fold 2021 H 70 control_ridge_shuffled {"alpha": 1.0} val {"mean_daily_ic": 0.00746392067272868, "n_days": 182, "pooled_spearman": 0.07538343488616786, "topk_mean_y": -55.494014921805096, "topk_mean_fwd": 0.29752963292089085, "n_picks": 144}
- CAD fold 2021 H 120 control_ridge_mutant {"alpha": 1.0} val {"mean_daily_ic": 0.9992544963669691, "n_days": 132, "pooled_spearman": 0.9994747219659799, "topk_mean_y": 79.87101186116537, "topk_mean_fwd": 2.391030808289846, "n_picks": 105}
- CAD fold 2021 H 120 control_ridge_shuffled {"alpha": 1.0} val {"mean_daily_ic": 0.01855278489523803, "n_days": 132, "pooled_spearman": 0.0362316361580629, "topk_mean_y": -140.38699835043045, "topk_mean_fwd": 0.026602032101003543, "n_picks": 105}
- CAD fold 2022 H 70 control_ridge_mutant {"alpha": 1.0} val {"mean_daily_ic": 0.9974669561294407, "n_days": 181, "pooled_spearman": 0.9977506011456654, "topk_mean_y": 49.99856925010681, "topk_mean_fwd": 0.8088187723834481, "n_picks": 144}
- CAD fold 2022 H 70 control_ridge_shuffled {"alpha": 1.0} val {"mean_daily_ic": 0.05368760873753461, "n_days": 181, "pooled_spearman": 0.05976529837123056, "topk_mean_y": 5.257483130489062, "topk_mean_fwd": 0.23005810991243278, "n_picks": 144}
- CAD fold 2022 H 120 control_ridge_mutant {"alpha": 1.0} val {"mean_daily_ic": 0.9971235621461763, "n_days": 131, "pooled_spearman": 0.9973571520832695, "topk_mean_y": 89.12235663487361, "topk_mean_fwd": 0.8746849831480247, "n_picks": 104}
- CAD fold 2022 H 120 control_ridge_shuffled {"alpha": 1.0} val {"mean_daily_ic": -0.10914810450902498, "n_days": 131, "pooled_spearman": -0.08055515325478346, "topk_mean_y": 4.26532372732002, "topk_mean_fwd": 0.22733816532239032, "n_picks": 104}
- CAD fold 2023 H 70 control_ridge_mutant {"alpha": 1.0} val {"mean_daily_ic": 0.99740154274326, "n_days": 180, "pooled_spearman": 0.9981472702112585, "topk_mean_y": 54.83211495993021, "topk_mean_fwd": 2.3241270543499426, "n_picks": 143}
- CAD fold 2023 H 70 control_ridge_shuffled {"alpha": 1.0} val {"mean_daily_ic": 0.0006494606990609898, "n_days": 180, "pooled_spearman": -0.018543656874207608, "topk_mean_y": -0.1403841698034243, "topk_mean_fwd": -0.0004243070823042751, "n_picks": 143}
- CAD fold 2023 H 120 control_ridge_mutant {"alpha": 1.0} val {"mean_daily_ic": 0.9961438897924456, "n_days": 130, "pooled_spearman": 0.9972733259969614, "topk_mean_y": 68.54039023686381, "topk_mean_fwd": 3.6218608577274582, "n_picks": 103}
- CAD fold 2023 H 120 control_ridge_shuffled {"alpha": 1.0} val {"mean_daily_ic": -0.0019470587506976902, "n_days": 130, "pooled_spearman": -0.012730200404694463, "topk_mean_y": -1.8142209772056745, "topk_mean_fwd": -0.0017307591613255513, "n_picks": 103}
- CAD fold 2024 H 70 control_ridge_mutant {"alpha": 1.0} val {"mean_daily_ic": 0.9976766822922057, "n_days": 180, "pooled_spearman": 0.9980551619032085, "topk_mean_y": 46.93492265181108, "topk_mean_fwd": 0.7753937077689004, "n_picks": 143}
- CAD fold 2024 H 70 control_ridge_shuffled {"alpha": 1.0} val {"mean_daily_ic": -0.023878739180070014, "n_days": 180, "pooled_spearman": -0.033433112695047944, "topk_mean_y": 0.8444414764017492, "topk_mean_fwd": 0.05063668922993348, "n_picks": 143}
- CAD fold 2024 H 120 control_ridge_mutant {"alpha": 1.0} val {"mean_daily_ic": 0.9969960788913994, "n_days": 130, "pooled_spearman": 0.9973359154445834, "topk_mean_y": 62.47842014646067, "topk_mean_fwd": 1.0862488353136674, "n_picks": 103}
- CAD fold 2024 H 120 control_ridge_shuffled {"alpha": 1.0} val {"mean_daily_ic": -0.013290371718644054, "n_days": 130, "pooled_spearman": -0.015757042852140555, "topk_mean_y": 1.8586347843836812, "topk_mean_fwd": 0.061167173046908045, "n_picks": 103}
- CAD fold 2025 H 70 control_ridge_mutant {"alpha": 1.0} val {"mean_daily_ic": 0.9981601753151925, "n_days": 182, "pooled_spearman": 0.9983465452465371, "topk_mean_y": 57.51162767410278, "topk_mean_fwd": 0.8730293407829272, "n_picks": 144}
- CAD fold 2025 H 70 control_ridge_shuffled {"alpha": 1.0} val {"mean_daily_ic": -0.015332173379326264, "n_days": 182, "pooled_spearman": -0.007016371688422897, "topk_mean_y": 3.768496352403114, "topk_mean_fwd": 0.10871515112456917, "n_picks": 144}
- CAD fold 2025 H 120 control_ridge_mutant {"alpha": 1.0} val {"mean_daily_ic": 0.9978430422880061, "n_days": 132, "pooled_spearman": 0.9980999968437936, "topk_mean_y": 103.49306139264787, "topk_mean_fwd": 1.4770500034093856, "n_picks": 105}
- CAD fold 2025 H 120 control_ridge_shuffled {"alpha": 1.0} val {"mean_daily_ic": 0.016433754632291707, "n_days": 132, "pooled_spearman": 0.0205294442752034, "topk_mean_y": 6.482300461048172, "topk_mean_fwd": 0.05844786673606861, "n_picks": 105}
- CAD fold 2026 H 70 control_ridge_mutant {"alpha": 1.0} val {"mean_daily_ic": 0.9986671779258094, "n_days": 181, "pooled_spearman": 0.9986667498764837, "topk_mean_y": 72.23047937287225, "topk_mean_fwd": 1.9679394368496206, "n_picks": 144}
- CAD fold 2026 H 70 control_ridge_shuffled {"alpha": 1.0} val {"mean_daily_ic": -0.004629033007145246, "n_days": 181, "pooled_spearman": -0.006811431339137095, "topk_mean_y": 10.577100487865714, "topk_mean_fwd": 0.5549469601456722, "n_picks": 144}
- CAD fold 2026 H 120 control_ridge_mutant {"alpha": 1.0} val {"mean_daily_ic": 0.9988425441671493, "n_days": 131, "pooled_spearman": 0.9987145478877397, "topk_mean_y": 103.48041358360878, "topk_mean_fwd": 2.6316658407449722, "n_picks": 104}
- CAD fold 2026 H 120 control_ridge_shuffled {"alpha": 1.0} val {"mean_daily_ic": -0.0009519477548312112, "n_days": 131, "pooled_spearman": -0.028625658850557612, "topk_mean_y": 6.5985596081815086, "topk_mean_fwd": 0.21049849470728077, "n_picks": 104}
