# P2-ML tune summary — 2026_12_05

Source: `reports/p2ml_ext_cad_2026_12_04.jsonl`

## CAD fold 2017 H 70 — lgb_huber_dist_ext (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.0618 | mean_daily_ic 0.1034, pooled_spearman 0.1006, topk_mean_y 0.4193, topk_mean_fwd 0.0190 | yes |

## CAD fold 2017 H 70 — lgb_huber_lmfemae (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.0481 | mean_daily_ic 0.0949, pooled_spearman 0.1047, topk_mean_y 0.9503, topk_mean_fwd -0.0122 | yes |

## CAD fold 2017 H 70 — lgb_huber_lvol (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.9411 | mean_daily_ic 0.9352, pooled_spearman 0.9302, topk_mean_y -2.3232, topk_mean_fwd -0.1676 | yes |

## CAD fold 2017 H 70 — ridge_dist_ext (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"alpha": 0.1}` | 0.0362 |  |  |
| `{"alpha": 1.0}` | 0.0363 | mean_daily_ic 0.0835, pooled_spearman 0.0775, topk_mean_y 0.5039, topk_mean_fwd 0.0113 | yes |
| `{"alpha": 10.0}` | 0.0362 |  |  |
| `{"alpha": 100.0}` | 0.0361 |  |  |

## CAD fold 2017 H 70 — ridge_lmfemae (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"alpha": 0.1}` | 0.0451 | mean_daily_ic 0.0878, pooled_spearman 0.0800, topk_mean_y 0.5668, topk_mean_fwd 0.0020 | yes |
| `{"alpha": 1.0}` | 0.0450 |  |  |
| `{"alpha": 10.0}` | 0.0449 |  |  |
| `{"alpha": 100.0}` | 0.0448 |  |  |

## CAD fold 2017 H 70 — ridge_lvol (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"alpha": 0.1}` | 0.7458 | mean_daily_ic 0.7428, pooled_spearman 0.7303, topk_mean_y -2.4984, topk_mean_fwd -0.0571 | yes |
| `{"alpha": 1.0}` | 0.7441 |  |  |
| `{"alpha": 10.0}` | 0.7420 |  |  |
| `{"alpha": 100.0}` | 0.7411 |  |  |

## CAD fold 2017 H 70 — xgb_tb_bin (select pr_auc)

| config | val pr_auc | test (selected only) | selected |
|---|---|---|---|
| `{"max_depth": 3}` | 0.7239 |  |  |
| `{"max_depth": 5}` | 0.7276 | pr_auc 0.5851, auc 0.5266, logloss 0.6835, prior_logloss 0.6836, test_rate 0.5693, train_rate 0.5763, top_decile_precision 0.6080, top_decile_lift 1.0679, topk_mean_y 0.6061, topk_mean_fwd 0.1216 | yes |

## CAD fold 2017 H 120 — lgb_huber_dist_ext (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.0033 | mean_daily_ic 0.1041, pooled_spearman 0.0964, topk_mean_y 0.3618, topk_mean_fwd 0.1510 | yes |

## CAD fold 2017 H 120 — lgb_huber_lmfemae (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | -0.0071 | mean_daily_ic 0.1109, pooled_spearman 0.1028, topk_mean_y 0.1284, topk_mean_fwd -0.0312 | yes |

## CAD fold 2017 H 120 — lgb_huber_lvol (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.9435 | mean_daily_ic 0.9410, pooled_spearman 0.9345, topk_mean_y -2.2624, topk_mean_fwd -0.3982 | yes |

## CAD fold 2017 H 120 — ridge_dist_ext (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"alpha": 0.1}` | 0.0541 |  |  |
| `{"alpha": 1.0}` | 0.0542 |  |  |
| `{"alpha": 10.0}` | 0.0545 | mean_daily_ic 0.0764, pooled_spearman 0.0587, topk_mean_y 0.5866, topk_mean_fwd -0.1156 | yes |
| `{"alpha": 100.0}` | 0.0543 |  |  |

## CAD fold 2017 H 120 — ridge_lmfemae (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"alpha": 0.1}` | 0.0672 |  |  |
| `{"alpha": 1.0}` | 0.0675 |  |  |
| `{"alpha": 10.0}` | 0.0677 | mean_daily_ic 0.0819, pooled_spearman 0.0634, topk_mean_y 0.2954, topk_mean_fwd -0.0376 | yes |
| `{"alpha": 100.0}` | 0.0676 |  |  |

## CAD fold 2017 H 120 — ridge_lvol (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"alpha": 0.1}` | 0.7511 | mean_daily_ic 0.7496, pooled_spearman 0.7390, topk_mean_y -2.4884, topk_mean_fwd -0.1781 | yes |
| `{"alpha": 1.0}` | 0.7498 |  |  |
| `{"alpha": 10.0}` | 0.7483 |  |  |
| `{"alpha": 100.0}` | 0.7474 |  |  |

## CAD fold 2017 H 120 — xgb_tb_bin (select pr_auc)

| config | val pr_auc | test (selected only) | selected |
|---|---|---|---|
| `{"max_depth": 3}` | 0.8628 | pr_auc 0.6132, auc 0.5409, logloss 0.6763, prior_logloss 0.6774, test_rate 0.5913, train_rate 0.6127, top_decile_precision 0.6332, top_decile_lift 1.0710, topk_mean_y 0.6313, topk_mean_fwd -0.0385 | yes |
| `{"max_depth": 5}` | 0.8606 |  |  |

## CAD fold 2018 H 70 — lgb_huber_dist_ext (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.1852 | mean_daily_ic 0.0283, pooled_spearman 0.0048, topk_mean_y 0.3656, topk_mean_fwd 0.1626 | yes |

## CAD fold 2018 H 70 — lgb_huber_lmfemae (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.1773 | mean_daily_ic 0.0324, pooled_spearman 0.0015, topk_mean_y 0.2265, topk_mean_fwd 0.0212 | yes |

## CAD fold 2018 H 70 — lgb_huber_lvol (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.9374 | mean_daily_ic 0.9057, pooled_spearman 0.8858, topk_mean_y -2.0920, topk_mean_fwd -0.1730 | yes |

## CAD fold 2018 H 70 — ridge_dist_ext (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"alpha": 0.1}` | 0.1013 | mean_daily_ic -0.0073, pooled_spearman -0.0624, topk_mean_y 0.5748, topk_mean_fwd -0.0441 | yes |
| `{"alpha": 1.0}` | 0.1012 |  |  |
| `{"alpha": 10.0}` | 0.1009 |  |  |
| `{"alpha": 100.0}` | 0.1006 |  |  |

## CAD fold 2018 H 70 — ridge_lmfemae (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"alpha": 0.1}` | 0.1043 | mean_daily_ic 0.0103, pooled_spearman -0.0433, topk_mean_y 0.0394, topk_mean_fwd 0.0184 | yes |
| `{"alpha": 1.0}` | 0.1042 |  |  |
| `{"alpha": 10.0}` | 0.1039 |  |  |
| `{"alpha": 100.0}` | 0.1035 |  |  |

## CAD fold 2018 H 70 — ridge_lvol (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"alpha": 0.1}` | 0.7434 | mean_daily_ic 0.6009, pooled_spearman 0.5927, topk_mean_y -3.4292, topk_mean_fwd 0.0374 | yes |
| `{"alpha": 1.0}` | 0.7431 |  |  |
| `{"alpha": 10.0}` | 0.7416 |  |  |
| `{"alpha": 100.0}` | 0.7409 |  |  |

## CAD fold 2018 H 70 — xgb_tb_bin (select pr_auc)

| config | val pr_auc | test (selected only) | selected |
|---|---|---|---|
| `{"max_depth": 3}` | 0.6261 |  |  |
| `{"max_depth": 5}` | 0.6314 | pr_auc 0.4831, auc 0.5031, logloss 0.7219, prior_logloss 0.7144, test_rate 0.4780, train_rate 0.5827, top_decile_precision 0.4902, top_decile_lift 1.0257, topk_mean_y 0.6784, topk_mean_fwd 0.0404 | yes |

## CAD fold 2018 H 120 — lgb_huber_dist_ext (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.2377 | mean_daily_ic 0.0589, pooled_spearman 0.0126, topk_mean_y 0.4244, topk_mean_fwd 0.2243 | yes |

## CAD fold 2018 H 120 — lgb_huber_lmfemae (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.2396 | mean_daily_ic 0.0586, pooled_spearman 0.0022, topk_mean_y 0.4296, topk_mean_fwd 0.0949 | yes |

## CAD fold 2018 H 120 — lgb_huber_lvol (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.9465 | mean_daily_ic 0.9123, pooled_spearman 0.8887, topk_mean_y -2.0560, topk_mean_fwd -0.1963 | yes |

## CAD fold 2018 H 120 — ridge_dist_ext (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"alpha": 0.1}` | 0.1376 | mean_daily_ic -0.0369, pooled_spearman -0.1354, topk_mean_y 0.5714, topk_mean_fwd -0.0786 | yes |
| `{"alpha": 1.0}` | 0.1369 |  |  |
| `{"alpha": 10.0}` | 0.1359 |  |  |
| `{"alpha": 100.0}` | 0.1356 |  |  |

## CAD fold 2018 H 120 — ridge_lmfemae (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"alpha": 0.1}` | 0.1347 | mean_daily_ic -0.0226, pooled_spearman -0.1178, topk_mean_y -0.6344, topk_mean_fwd -0.1312 | yes |
| `{"alpha": 1.0}` | 0.1340 |  |  |
| `{"alpha": 10.0}` | 0.1331 |  |  |
| `{"alpha": 100.0}` | 0.1329 |  |  |

## CAD fold 2018 H 120 — ridge_lvol (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"alpha": 0.1}` | 0.7610 | mean_daily_ic 0.6026, pooled_spearman 0.5810, topk_mean_y -3.3145, topk_mean_fwd 0.0235 | yes |
| `{"alpha": 1.0}` | 0.7603 |  |  |
| `{"alpha": 10.0}` | 0.7582 |  |  |
| `{"alpha": 100.0}` | 0.7573 |  |  |

## CAD fold 2018 H 120 — xgb_tb_bin (select pr_auc)

| config | val pr_auc | test (selected only) | selected |
|---|---|---|---|
| `{"max_depth": 3}` | 0.6707 |  |  |
| `{"max_depth": 5}` | 0.6769 | pr_auc 0.5007, auc 0.4996, logloss 0.7384, prior_logloss 0.7263, test_rate 0.4912, train_rate 0.6184, top_decile_precision 0.5073, top_decile_lift 1.0328, topk_mean_y 0.7789, topk_mean_fwd 0.1618 | yes |

## CAD fold 2019 H 70 — lgb_huber_dist_ext (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.0004 | mean_daily_ic 0.1174, pooled_spearman 0.1108, topk_mean_y 0.4536, topk_mean_fwd -0.0466 | yes |

## CAD fold 2019 H 70 — lgb_huber_lmfemae (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.0135 | mean_daily_ic 0.1320, pooled_spearman 0.1010, topk_mean_y 0.3398, topk_mean_fwd -0.0758 | yes |

## CAD fold 2019 H 70 — lgb_huber_lvol (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.9092 | mean_daily_ic 0.9013, pooled_spearman 0.8130, topk_mean_y -2.2038, topk_mean_fwd 0.3036 | yes |

## CAD fold 2019 H 70 — ridge_dist_ext (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"alpha": 0.1}` | -0.0078 | mean_daily_ic 0.0795, pooled_spearman 0.0157, topk_mean_y 0.6244, topk_mean_fwd -0.1148 | yes |
| `{"alpha": 1.0}` | -0.0079 |  |  |
| `{"alpha": 10.0}` | -0.0081 |  |  |
| `{"alpha": 100.0}` | -0.0087 |  |  |

## CAD fold 2019 H 70 — ridge_lmfemae (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"alpha": 0.1}` | 0.0112 | mean_daily_ic 0.0795, pooled_spearman 0.0188, topk_mean_y 1.5382, topk_mean_fwd 0.1338 | yes |
| `{"alpha": 1.0}` | 0.0112 |  |  |
| `{"alpha": 10.0}` | 0.0110 |  |  |
| `{"alpha": 100.0}` | 0.0109 |  |  |

## CAD fold 2019 H 70 — ridge_lvol (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"alpha": 0.1}` | 0.5926 | mean_daily_ic 0.7529, pooled_spearman 0.6677, topk_mean_y -2.1710, topk_mean_fwd 0.2250 | yes |
| `{"alpha": 1.0}` | 0.5920 |  |  |
| `{"alpha": 10.0}` | 0.5909 |  |  |
| `{"alpha": 100.0}` | 0.5901 |  |  |

## CAD fold 2019 H 70 — xgb_tb_bin (select pr_auc)

| config | val pr_auc | test (selected only) | selected |
|---|---|---|---|
| `{"max_depth": 3}` | 0.4732 | pr_auc 0.6019, auc 0.4638, logloss 0.6662, prior_logloss 0.6661, test_rate 0.6212, train_rate 0.5852, top_decile_precision 0.5559, top_decile_lift 0.8948, topk_mean_y 0.5779, topk_mean_fwd 0.0156 | yes |
| `{"max_depth": 5}` | 0.4699 |  |  |

## CAD fold 2019 H 120 — lgb_huber_dist_ext (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.0650 | mean_daily_ic 0.0771, pooled_spearman 0.0631, topk_mean_y 0.5142, topk_mean_fwd -0.0655 | yes |

## CAD fold 2019 H 120 — lgb_huber_lmfemae (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.0721 | mean_daily_ic 0.0903, pooled_spearman 0.0733, topk_mean_y 1.3022, topk_mean_fwd 0.0982 | yes |

## CAD fold 2019 H 120 — lgb_huber_lvol (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.9219 | mean_daily_ic 0.8652, pooled_spearman 0.6757, topk_mean_y -2.2792, topk_mean_fwd 0.6796 | yes |

## CAD fold 2019 H 120 — ridge_dist_ext (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"alpha": 0.1}` | -0.0327 | mean_daily_ic 0.0572, pooled_spearman -0.0104, topk_mean_y 0.5877, topk_mean_fwd -0.0752 | yes |
| `{"alpha": 1.0}` | -0.0328 |  |  |
| `{"alpha": 10.0}` | -0.0329 |  |  |
| `{"alpha": 100.0}` | -0.0329 |  |  |

## CAD fold 2019 H 120 — ridge_lmfemae (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"alpha": 0.1}` | -0.0157 | mean_daily_ic 0.0524, pooled_spearman -0.0151, topk_mean_y 0.8186, topk_mean_fwd 0.0738 | yes |
| `{"alpha": 1.0}` | -0.0158 |  |  |
| `{"alpha": 10.0}` | -0.0158 |  |  |
| `{"alpha": 100.0}` | -0.0159 |  |  |

## CAD fold 2019 H 120 — ridge_lvol (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"alpha": 0.1}` | 0.5624 | mean_daily_ic 0.7267, pooled_spearman 0.5507, topk_mean_y -2.2193, topk_mean_fwd 0.6402 | yes |
| `{"alpha": 1.0}` | 0.5619 |  |  |
| `{"alpha": 10.0}` | 0.5608 |  |  |
| `{"alpha": 100.0}` | 0.5599 |  |  |

## CAD fold 2019 H 120 — xgb_tb_bin (select pr_auc)

| config | val pr_auc | test (selected only) | selected |
|---|---|---|---|
| `{"max_depth": 3}` | 0.5169 | pr_auc 0.6134, auc 0.5289, logloss 0.6742, prior_logloss 0.6743, test_rate 0.5994, train_rate 0.6217, top_decile_precision 0.6437, top_decile_lift 1.0738, topk_mean_y 0.6030, topk_mean_fwd -0.0407 | yes |
| `{"max_depth": 5}` | 0.5077 |  |  |

## CAD fold 2020 H 70 — lgb_huber_dist_ext (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.1555 | mean_daily_ic 0.0259, pooled_spearman -0.1156, topk_mean_y 0.2970, topk_mean_fwd 0.4027 | yes |

## CAD fold 2020 H 70 — lgb_huber_lmfemae (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.1553 | mean_daily_ic 0.0307, pooled_spearman -0.1199, topk_mean_y 0.2503, topk_mean_fwd 0.1814 | yes |

## CAD fold 2020 H 70 — lgb_huber_lvol (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.9312 | mean_daily_ic 0.8540, pooled_spearman 0.4950, topk_mean_y -2.2641, topk_mean_fwd 0.8507 | yes |

## CAD fold 2020 H 70 — ridge_dist_ext (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"alpha": 0.1}` | 0.1196 |  |  |
| `{"alpha": 1.0}` | 0.1203 |  |  |
| `{"alpha": 10.0}` | 0.1214 |  |  |
| `{"alpha": 100.0}` | 0.1220 | mean_daily_ic 0.0842, pooled_spearman -0.0322, topk_mean_y 0.4363, topk_mean_fwd 0.2805 | yes |

## CAD fold 2020 H 70 — ridge_lmfemae (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"alpha": 0.1}` | 0.1153 |  |  |
| `{"alpha": 1.0}` | 0.1159 |  |  |
| `{"alpha": 10.0}` | 0.1167 |  |  |
| `{"alpha": 100.0}` | 0.1170 | mean_daily_ic 0.0782, pooled_spearman -0.0263, topk_mean_y 1.8521, topk_mean_fwd 0.4492 | yes |

## CAD fold 2020 H 70 — ridge_lvol (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"alpha": 0.1}` | 0.7607 | mean_daily_ic 0.6653, pooled_spearman 0.5053, topk_mean_y -2.3190, topk_mean_fwd 0.5871 | yes |
| `{"alpha": 1.0}` | 0.7594 |  |  |
| `{"alpha": 10.0}` | 0.7564 |  |  |
| `{"alpha": 100.0}` | 0.7549 |  |  |

## CAD fold 2020 H 70 — xgb_tb_bin (select pr_auc)

| config | val pr_auc | test (selected only) | selected |
|---|---|---|---|
| `{"max_depth": 3}` | 0.6575 | pr_auc 0.6562, auc 0.4669, logloss 0.6617, prior_logloss 0.6555, test_rate 0.6594, train_rate 0.5775, top_decile_precision 0.6998, top_decile_lift 1.0612, topk_mean_y 0.8250, topk_mean_fwd 0.3916 | yes |
| `{"max_depth": 5}` | 0.6559 |  |  |

## CAD fold 2020 H 120 — lgb_huber_dist_ext (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.1905 | mean_daily_ic 0.0464, pooled_spearman -0.0486, topk_mean_y 0.1404, topk_mean_fwd 0.8407 | yes |

## CAD fold 2020 H 120 — lgb_huber_lmfemae (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.1883 | mean_daily_ic 0.0394, pooled_spearman -0.0588, topk_mean_y 0.8476, topk_mean_fwd 0.3998 | yes |

## CAD fold 2020 H 120 — lgb_huber_lvol (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.9370 | mean_daily_ic 0.8708, pooled_spearman 0.5639, topk_mean_y -2.3526, topk_mean_fwd 1.3765 | yes |

## CAD fold 2020 H 120 — ridge_dist_ext (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"alpha": 0.1}` | 0.1430 |  |  |
| `{"alpha": 1.0}` | 0.1463 |  |  |
| `{"alpha": 10.0}` | 0.1519 |  |  |
| `{"alpha": 100.0}` | 0.1533 | mean_daily_ic 0.1025, pooled_spearman 0.0042, topk_mean_y 0.4010, topk_mean_fwd 0.2943 | yes |

## CAD fold 2020 H 120 — ridge_lmfemae (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"alpha": 0.1}` | 0.1275 |  |  |
| `{"alpha": 1.0}` | 0.1300 |  |  |
| `{"alpha": 10.0}` | 0.1344 |  |  |
| `{"alpha": 100.0}` | 0.1354 | mean_daily_ic 0.0939, pooled_spearman 0.0102, topk_mean_y 1.9930, topk_mean_fwd 0.8017 | yes |

## CAD fold 2020 H 120 — ridge_lvol (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"alpha": 0.1}` | 0.7604 | mean_daily_ic 0.6745, pooled_spearman 0.5368, topk_mean_y -2.3909, topk_mean_fwd 1.2463 | yes |
| `{"alpha": 1.0}` | 0.7590 |  |  |
| `{"alpha": 10.0}` | 0.7565 |  |  |
| `{"alpha": 100.0}` | 0.7551 |  |  |

## CAD fold 2020 H 120 — xgb_tb_bin (select pr_auc)

| config | val pr_auc | test (selected only) | selected |
|---|---|---|---|
| `{"max_depth": 3}` | 0.7304 | pr_auc 0.7376, auc 0.4946, logloss 0.6258, prior_logloss 0.6232, test_rate 0.7065, train_rate 0.6159, top_decile_precision 0.8838, top_decile_lift 1.2509, topk_mean_y 0.8950, topk_mean_fwd 0.6561 | yes |
| `{"max_depth": 5}` | 0.7303 |  |  |

## CAD fold 2021 H 70 — lgb_huber_dist_ext (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | -0.0293 | mean_daily_ic 0.0800, pooled_spearman 0.0533, topk_mean_y 0.4926, topk_mean_fwd -0.0609 | yes |

## CAD fold 2021 H 70 — lgb_huber_lmfemae (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | -0.0304 | mean_daily_ic 0.0811, pooled_spearman 0.0577, topk_mean_y 0.9252, topk_mean_fwd 0.0785 | yes |

## CAD fold 2021 H 70 — lgb_huber_lvol (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.8161 | mean_daily_ic 0.9338, pooled_spearman 0.9175, topk_mean_y -2.7195, topk_mean_fwd 0.4123 | yes |

## CAD fold 2021 H 70 — ridge_dist_ext (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"alpha": 0.1}` | 0.1081 |  |  |
| `{"alpha": 1.0}` | 0.1083 |  |  |
| `{"alpha": 10.0}` | 0.1086 | mean_daily_ic 0.0795, pooled_spearman 0.0650, topk_mean_y 0.5741, topk_mean_fwd -0.0756 | yes |
| `{"alpha": 100.0}` | 0.1086 |  |  |

## CAD fold 2021 H 70 — ridge_lmfemae (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"alpha": 0.1}` | 0.1040 |  |  |
| `{"alpha": 1.0}` | 0.1042 |  |  |
| `{"alpha": 10.0}` | 0.1046 | mean_daily_ic 0.0838, pooled_spearman 0.0745, topk_mean_y 1.0251, topk_mean_fwd 0.0814 | yes |
| `{"alpha": 100.0}` | 0.1046 |  |  |

## CAD fold 2021 H 70 — ridge_lvol (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"alpha": 0.1}` | 0.6679 | mean_daily_ic 0.7654, pooled_spearman 0.7619, topk_mean_y -2.8441, topk_mean_fwd 0.4015 | yes |
| `{"alpha": 1.0}` | 0.6661 |  |  |
| `{"alpha": 10.0}` | 0.6621 |  |  |
| `{"alpha": 100.0}` | 0.6600 |  |  |

## CAD fold 2021 H 70 — xgb_tb_bin (select pr_auc)

| config | val pr_auc | test (selected only) | selected |
|---|---|---|---|
| `{"max_depth": 3}` | 0.6411 | pr_auc 0.6583, auc 0.4830, logloss 0.6542, prior_logloss 0.6543, test_rate 0.6654, train_rate 0.5758, top_decile_precision 0.7161, top_decile_lift 1.0762, topk_mean_y 0.8191, topk_mean_fwd 0.1294 | yes |
| `{"max_depth": 5}` | 0.6071 |  |  |

## CAD fold 2021 H 120 — lgb_huber_dist_ext (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | -0.0984 | mean_daily_ic 0.0938, pooled_spearman 0.0825, topk_mean_y 0.5992, topk_mean_fwd -0.0812 | yes |

## CAD fold 2021 H 120 — lgb_huber_lmfemae (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | -0.0955 | mean_daily_ic 0.1286, pooled_spearman 0.1223, topk_mean_y 1.5476, topk_mean_fwd 0.4978 | yes |

## CAD fold 2021 H 120 — lgb_huber_lvol (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.8093 | mean_daily_ic 0.9377, pooled_spearman 0.9102, topk_mean_y -2.7525, topk_mean_fwd 0.5495 | yes |

## CAD fold 2021 H 120 — ridge_dist_ext (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"alpha": 0.1}` | 0.0540 |  |  |
| `{"alpha": 1.0}` | 0.0545 |  |  |
| `{"alpha": 10.0}` | 0.0554 |  |  |
| `{"alpha": 100.0}` | 0.0557 | mean_daily_ic 0.1063, pooled_spearman 0.1010, topk_mean_y 0.6085, topk_mean_fwd -0.0648 | yes |

## CAD fold 2021 H 120 — ridge_lmfemae (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"alpha": 0.1}` | 0.0552 |  |  |
| `{"alpha": 1.0}` | 0.0556 |  |  |
| `{"alpha": 10.0}` | 0.0564 |  |  |
| `{"alpha": 100.0}` | 0.0567 | mean_daily_ic 0.1019, pooled_spearman 0.1015, topk_mean_y 1.4296, topk_mean_fwd 0.1716 | yes |

## CAD fold 2021 H 120 — ridge_lvol (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"alpha": 0.1}` | 0.6801 | mean_daily_ic 0.7704, pooled_spearman 0.7653, topk_mean_y -2.8650, topk_mean_fwd 0.9900 | yes |
| `{"alpha": 1.0}` | 0.6787 |  |  |
| `{"alpha": 10.0}` | 0.6759 |  |  |
| `{"alpha": 100.0}` | 0.6744 |  |  |

## CAD fold 2021 H 120 — xgb_tb_bin (select pr_auc)

| config | val pr_auc | test (selected only) | selected |
|---|---|---|---|
| `{"max_depth": 3}` | 0.6577 | pr_auc 0.7682, auc 0.5725, logloss 0.6136, prior_logloss 0.6192, test_rate 0.7217, train_rate 0.6090, top_decile_precision 0.8042, top_decile_lift 1.1143, topk_mean_y 0.8894, topk_mean_fwd 1.2319 | yes |
| `{"max_depth": 5}` | 0.6525 |  |  |

## CAD fold 2022 H 70 — lgb_huber_dist_ext (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.1213 | mean_daily_ic -0.0346, pooled_spearman -0.0715, topk_mean_y 0.5747, topk_mean_fwd -0.0792 | yes |

## CAD fold 2022 H 70 — lgb_huber_lmfemae (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.1226 | mean_daily_ic -0.0410, pooled_spearman -0.0701, topk_mean_y 1.8452, topk_mean_fwd 0.7501 | yes |

## CAD fold 2022 H 70 — lgb_huber_lvol (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.9362 | mean_daily_ic 0.9165, pooled_spearman 0.8889, topk_mean_y -2.6862, topk_mean_fwd 0.1428 | yes |

## CAD fold 2022 H 70 — ridge_dist_ext (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"alpha": 0.1}` | 0.0670 |  |  |
| `{"alpha": 1.0}` | 0.0671 |  |  |
| `{"alpha": 10.0}` | 0.0677 |  |  |
| `{"alpha": 100.0}` | 0.0679 | mean_daily_ic -0.0662, pooled_spearman -0.1264, topk_mean_y 0.3825, topk_mean_fwd 0.1494 | yes |

## CAD fold 2022 H 70 — ridge_lmfemae (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"alpha": 0.1}` | 0.0664 |  |  |
| `{"alpha": 1.0}` | 0.0666 |  |  |
| `{"alpha": 10.0}` | 0.0673 |  |  |
| `{"alpha": 100.0}` | 0.0675 | mean_daily_ic -0.0453, pooled_spearman -0.0971, topk_mean_y 0.1868, topk_mean_fwd 0.1321 | yes |

## CAD fold 2022 H 70 — ridge_lvol (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"alpha": 0.1}` | 0.7923 | mean_daily_ic 0.6177, pooled_spearman 0.5681, topk_mean_y -3.7681, topk_mean_fwd 0.1467 | yes |
| `{"alpha": 1.0}` | 0.7913 |  |  |
| `{"alpha": 10.0}` | 0.7880 |  |  |
| `{"alpha": 100.0}` | 0.7857 |  |  |

## CAD fold 2022 H 70 — xgb_tb_bin (select pr_auc)

| config | val pr_auc | test (selected only) | selected |
|---|---|---|---|
| `{"max_depth": 3}` | 0.7286 |  |  |
| `{"max_depth": 5}` | 0.7339 | pr_auc 0.4776, auc 0.4502, logloss 0.7045, prior_logloss 0.7023, test_rate 0.5112, train_rate 0.5791, top_decile_precision 0.4222, top_decile_lift 0.8259, topk_mean_y 0.8182, topk_mean_fwd 0.6159 | yes |

## CAD fold 2022 H 120 — lgb_huber_dist_ext (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.1836 | mean_daily_ic -0.0470, pooled_spearman -0.0871, topk_mean_y 0.5040, topk_mean_fwd 0.2323 | yes |

## CAD fold 2022 H 120 — lgb_huber_lmfemae (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.2024 | mean_daily_ic -0.0487, pooled_spearman -0.0873, topk_mean_y 1.9600, topk_mean_fwd 0.6606 | yes |

## CAD fold 2022 H 120 — lgb_huber_lvol (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.9426 | mean_daily_ic 0.9181, pooled_spearman 0.8854, topk_mean_y -2.6207, topk_mean_fwd 0.5309 | yes |

## CAD fold 2022 H 120 — ridge_dist_ext (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"alpha": 0.1}` | 0.1289 | mean_daily_ic -0.0693, pooled_spearman -0.1285, topk_mean_y 0.5592, topk_mean_fwd -0.0621 | yes |
| `{"alpha": 1.0}` | 0.1276 |  |  |
| `{"alpha": 10.0}` | 0.1243 |  |  |
| `{"alpha": 100.0}` | 0.1226 |  |  |

## CAD fold 2022 H 120 — ridge_lmfemae (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"alpha": 0.1}` | 0.1033 | mean_daily_ic -0.0502, pooled_spearman -0.0979, topk_mean_y -0.0805, topk_mean_fwd 0.0066 | yes |
| `{"alpha": 1.0}` | 0.1024 |  |  |
| `{"alpha": 10.0}` | 0.1003 |  |  |
| `{"alpha": 100.0}` | 0.0991 |  |  |

## CAD fold 2022 H 120 — ridge_lvol (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"alpha": 0.1}` | 0.7893 | mean_daily_ic 0.6268, pooled_spearman 0.5668, topk_mean_y -3.7709, topk_mean_fwd 0.2549 | yes |
| `{"alpha": 1.0}` | 0.7889 |  |  |
| `{"alpha": 10.0}` | 0.7867 |  |  |
| `{"alpha": 100.0}` | 0.7847 |  |  |

## CAD fold 2022 H 120 — xgb_tb_bin (select pr_auc)

| config | val pr_auc | test (selected only) | selected |
|---|---|---|---|
| `{"max_depth": 3}` | 0.8545 |  |  |
| `{"max_depth": 5}` | 0.8605 | pr_auc 0.5083, auc 0.4421, logloss 0.7097, prior_logloss 0.7039, test_rate 0.5267, train_rate 0.6036, top_decile_precision 0.5251, top_decile_lift 0.9968, topk_mean_y 0.8939, topk_mean_fwd 0.8257 | yes |

## CAD fold 2023 H 70 — lgb_huber_dist_ext (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.0030 | mean_daily_ic 0.0448, pooled_spearman 0.0083, topk_mean_y 0.3315, topk_mean_fwd 0.1120 | yes |

## CAD fold 2023 H 70 — lgb_huber_lmfemae (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | -0.0060 | mean_daily_ic 0.0408, pooled_spearman -0.0018, topk_mean_y 0.9423, topk_mean_fwd 0.0327 | yes |

## CAD fold 2023 H 70 — lgb_huber_lvol (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.9155 | mean_daily_ic 0.8818, pooled_spearman 0.8682, topk_mean_y -2.7866, topk_mean_fwd 0.5349 | yes |

## CAD fold 2023 H 70 — ridge_dist_ext (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"alpha": 0.1}` | -0.0655 | mean_daily_ic 0.0040, pooled_spearman -0.0711, topk_mean_y 0.4010, topk_mean_fwd 0.1036 | yes |
| `{"alpha": 1.0}` | -0.0655 |  |  |
| `{"alpha": 10.0}` | -0.0656 |  |  |
| `{"alpha": 100.0}` | -0.0658 |  |  |

## CAD fold 2023 H 70 — ridge_lmfemae (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"alpha": 0.1}` | -0.0431 | mean_daily_ic 0.0071, pooled_spearman -0.0596, topk_mean_y 0.3458, topk_mean_fwd 0.0413 | yes |
| `{"alpha": 1.0}` | -0.0431 |  |  |
| `{"alpha": 10.0}` | -0.0433 |  |  |
| `{"alpha": 100.0}` | -0.0435 |  |  |

## CAD fold 2023 H 70 — ridge_lvol (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"alpha": 0.1}` | 0.6460 | mean_daily_ic 0.5891, pooled_spearman 0.5815, topk_mean_y -2.9826, topk_mean_fwd 0.1904 | yes |
| `{"alpha": 1.0}` | 0.6453 |  |  |
| `{"alpha": 10.0}` | 0.6432 |  |  |
| `{"alpha": 100.0}` | 0.6418 |  |  |

## CAD fold 2023 H 70 — xgb_tb_bin (select pr_auc)

| config | val pr_auc | test (selected only) | selected |
|---|---|---|---|
| `{"max_depth": 3}` | 0.4326 |  |  |
| `{"max_depth": 5}` | 0.4401 | pr_auc 0.5340, auc 0.4781, logloss 0.7012, prior_logloss 0.6972, test_rate 0.5354, train_rate 0.5921, top_decile_precision 0.5602, top_decile_lift 1.0464, topk_mean_y 0.8333, topk_mean_fwd 0.1606 | yes |

## CAD fold 2023 H 120 — lgb_huber_dist_ext (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.0179 | mean_daily_ic 0.0439, pooled_spearman 0.0052, topk_mean_y 0.3308, topk_mean_fwd 0.1499 | yes |

## CAD fold 2023 H 120 — lgb_huber_lmfemae (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.0154 | mean_daily_ic 0.0364, pooled_spearman -0.0143, topk_mean_y 1.6639, topk_mean_fwd 0.1805 | yes |

## CAD fold 2023 H 120 — lgb_huber_lvol (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.9107 | mean_daily_ic 0.8900, pooled_spearman 0.8788, topk_mean_y -2.8311, topk_mean_fwd 0.8177 | yes |

## CAD fold 2023 H 120 — ridge_dist_ext (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"alpha": 0.1}` | -0.0695 | mean_daily_ic 0.0077, pooled_spearman -0.0779, topk_mean_y 0.3956, topk_mean_fwd -0.0033 | yes |
| `{"alpha": 1.0}` | -0.0701 |  |  |
| `{"alpha": 10.0}` | -0.0716 |  |  |
| `{"alpha": 100.0}` | -0.0721 |  |  |

## CAD fold 2023 H 120 — ridge_lmfemae (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"alpha": 0.1}` | -0.0544 | mean_daily_ic 0.0093, pooled_spearman -0.0696, topk_mean_y 0.3518, topk_mean_fwd 0.0982 | yes |
| `{"alpha": 1.0}` | -0.0550 |  |  |
| `{"alpha": 10.0}` | -0.0562 |  |  |
| `{"alpha": 100.0}` | -0.0567 |  |  |

## CAD fold 2023 H 120 — ridge_lvol (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"alpha": 0.1}` | 0.6462 | mean_daily_ic 0.5979, pooled_spearman 0.5919, topk_mean_y -2.9896, topk_mean_fwd 0.2930 | yes |
| `{"alpha": 1.0}` | 0.6458 |  |  |
| `{"alpha": 10.0}` | 0.6444 |  |  |
| `{"alpha": 100.0}` | 0.6433 |  |  |

## CAD fold 2023 H 120 — xgb_tb_bin (select pr_auc)

| config | val pr_auc | test (selected only) | selected |
|---|---|---|---|
| `{"max_depth": 3}` | 0.4265 |  |  |
| `{"max_depth": 5}` | 0.4317 | pr_auc 0.5781, auc 0.4700, logloss 0.6968, prior_logloss 0.6847, test_rate 0.5789, train_rate 0.6227, top_decile_precision 0.6124, top_decile_lift 1.0580, topk_mean_y 0.9697, topk_mean_fwd 0.3385 | yes |

## CAD fold 2024 H 70 — lgb_huber_dist_ext (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | -0.0214 | mean_daily_ic 0.0762, pooled_spearman 0.0671, topk_mean_y 0.4447, topk_mean_fwd 0.2837 | yes |

## CAD fold 2024 H 70 — lgb_huber_lmfemae (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | -0.0259 | mean_daily_ic 0.0531, pooled_spearman 0.0471, topk_mean_y -0.3198, topk_mean_fwd 0.1416 | yes |

## CAD fold 2024 H 70 — lgb_huber_lvol (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.8823 | mean_daily_ic 0.8857, pooled_spearman 0.8817, topk_mean_y -2.5260, topk_mean_fwd 1.6233 | yes |

## CAD fold 2024 H 70 — ridge_dist_ext (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"alpha": 0.1}` | -0.0161 | mean_daily_ic 0.0652, pooled_spearman 0.0706, topk_mean_y 0.4478, topk_mean_fwd 0.4645 | yes |
| `{"alpha": 1.0}` | -0.0165 |  |  |
| `{"alpha": 10.0}` | -0.0174 |  |  |
| `{"alpha": 100.0}` | -0.0178 |  |  |

## CAD fold 2024 H 70 — ridge_lmfemae (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"alpha": 0.1}` | -0.0080 | mean_daily_ic 0.0671, pooled_spearman 0.0740, topk_mean_y 0.6478, topk_mean_fwd 0.2241 | yes |
| `{"alpha": 1.0}` | -0.0083 |  |  |
| `{"alpha": 10.0}` | -0.0089 |  |  |
| `{"alpha": 100.0}` | -0.0092 |  |  |

## CAD fold 2024 H 70 — ridge_lvol (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"alpha": 0.1}` | 0.5889 | mean_daily_ic 0.6228, pooled_spearman 0.6172, topk_mean_y -2.7412, topk_mean_fwd 1.5348 | yes |
| `{"alpha": 1.0}` | 0.5887 |  |  |
| `{"alpha": 10.0}` | 0.5875 |  |  |
| `{"alpha": 100.0}` | 0.5868 |  |  |

## CAD fold 2024 H 70 — xgb_tb_bin (select pr_auc)

| config | val pr_auc | test (selected only) | selected |
|---|---|---|---|
| `{"max_depth": 3}` | 0.4664 | pr_auc 0.6383, auc 0.4926, logloss 0.6597, prior_logloss 0.6598, test_rate 0.6426, train_rate 0.5812, top_decile_precision 0.6224, top_decile_lift 0.9686, topk_mean_y 0.3900, topk_mean_fwd 0.1289 | yes |
| `{"max_depth": 5}` | 0.4652 |  |  |

## CAD fold 2024 H 120 — lgb_huber_dist_ext (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | -0.0300 | mean_daily_ic 0.0891, pooled_spearman 0.0827, topk_mean_y 0.5103, topk_mean_fwd -0.0635 | yes |

## CAD fold 2024 H 120 — lgb_huber_lmfemae (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | -0.0326 | mean_daily_ic 0.0703, pooled_spearman 0.0693, topk_mean_y 1.1928, topk_mean_fwd 0.4717 | yes |

## CAD fold 2024 H 120 — lgb_huber_lvol (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.8910 | mean_daily_ic 0.8933, pooled_spearman 0.8798, topk_mean_y -2.5726, topk_mean_fwd 5.1967 | yes |

## CAD fold 2024 H 120 — ridge_dist_ext (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"alpha": 0.1}` | -0.0127 | mean_daily_ic 0.0785, pooled_spearman 0.0848, topk_mean_y 0.3030, topk_mean_fwd 1.2777 | yes |
| `{"alpha": 1.0}` | -0.0132 |  |  |
| `{"alpha": 10.0}` | -0.0146 |  |  |
| `{"alpha": 100.0}` | -0.0153 |  |  |

## CAD fold 2024 H 120 — ridge_lmfemae (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"alpha": 0.1}` | -0.0031 | mean_daily_ic 0.0816, pooled_spearman 0.0923, topk_mean_y 1.3954, topk_mean_fwd 1.7459 | yes |
| `{"alpha": 1.0}` | -0.0035 |  |  |
| `{"alpha": 10.0}` | -0.0046 |  |  |
| `{"alpha": 100.0}` | -0.0053 |  |  |

## CAD fold 2024 H 120 — ridge_lvol (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"alpha": 0.1}` | 0.6136 | mean_daily_ic 0.6272, pooled_spearman 0.6077, topk_mean_y -2.7494, topk_mean_fwd 4.7171 | yes |
| `{"alpha": 1.0}` | 0.6133 |  |  |
| `{"alpha": 10.0}` | 0.6122 |  |  |
| `{"alpha": 100.0}` | 0.6115 |  |  |

## CAD fold 2024 H 120 — xgb_tb_bin (select pr_auc)

| config | val pr_auc | test (selected only) | selected |
|---|---|---|---|
| `{"max_depth": 3}` | 0.5097 |  |  |
| `{"max_depth": 5}` | 0.5420 | pr_auc 0.6959, auc 0.5155, logloss 0.6336, prior_logloss 0.6336, test_rate 0.6861, train_rate 0.6134, top_decile_precision 0.7187, top_decile_lift 1.0475, topk_mean_y 0.6650, topk_mean_fwd 0.6406 | yes |

## CAD fold 2025 H 70 — lgb_huber_dist_ext (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.0962 | mean_daily_ic 0.0331, pooled_spearman 0.0428, topk_mean_y 0.4623, topk_mean_fwd 0.5406 | yes |

## CAD fold 2025 H 70 — lgb_huber_lmfemae (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.0608 | mean_daily_ic 0.0293, pooled_spearman 0.0468, topk_mean_y 1.8606, topk_mean_fwd 0.6837 | yes |

## CAD fold 2025 H 70 — lgb_huber_lvol (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.8952 | mean_daily_ic 0.8839, pooled_spearman 0.8329, topk_mean_y -2.5220, topk_mean_fwd 4.5158 | yes |

## CAD fold 2025 H 70 — ridge_dist_ext (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"alpha": 0.1}` | 0.0827 | mean_daily_ic 0.0069, pooled_spearman 0.0062, topk_mean_y 0.3513, topk_mean_fwd 0.5219 | yes |
| `{"alpha": 1.0}` | 0.0824 |  |  |
| `{"alpha": 10.0}` | 0.0812 |  |  |
| `{"alpha": 100.0}` | 0.0806 |  |  |

## CAD fold 2025 H 70 — ridge_lmfemae (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"alpha": 0.1}` | 0.0818 | mean_daily_ic 0.0050, pooled_spearman 0.0010, topk_mean_y 1.0885, topk_mean_fwd 0.7487 | yes |
| `{"alpha": 1.0}` | 0.0816 |  |  |
| `{"alpha": 10.0}` | 0.0806 |  |  |
| `{"alpha": 100.0}` | 0.0805 |  |  |

## CAD fold 2025 H 70 — ridge_lvol (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"alpha": 0.1}` | 0.6290 | mean_daily_ic 0.5973, pooled_spearman 0.5665, topk_mean_y -2.6526, topk_mean_fwd 4.0499 | yes |
| `{"alpha": 1.0}` | 0.6287 |  |  |
| `{"alpha": 10.0}` | 0.6270 |  |  |
| `{"alpha": 100.0}` | 0.6261 |  |  |

## CAD fold 2025 H 70 — xgb_tb_bin (select pr_auc)

| config | val pr_auc | test (selected only) | selected |
|---|---|---|---|
| `{"max_depth": 3}` | 0.6879 |  |  |
| `{"max_depth": 5}` | 0.7035 | pr_auc 0.7411, auc 0.5637, logloss 0.6435, prior_logloss 0.6449, test_rate 0.6924, train_rate 0.5781, top_decile_precision 0.8059, top_decile_lift 1.1640, topk_mean_y 0.8693, topk_mean_fwd 0.7132 | yes |

## CAD fold 2025 H 120 — lgb_huber_dist_ext (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.0752 | mean_daily_ic 0.0459, pooled_spearman 0.0552, topk_mean_y 0.4642, topk_mean_fwd 0.5043 | yes |

## CAD fold 2025 H 120 — lgb_huber_lmfemae (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.0756 | mean_daily_ic 0.0413, pooled_spearman 0.0486, topk_mean_y 1.9707, topk_mean_fwd 0.7644 | yes |

## CAD fold 2025 H 120 — lgb_huber_lvol (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.9029 | mean_daily_ic 0.8946, pooled_spearman 0.8576, topk_mean_y -2.6836, topk_mean_fwd 4.6973 | yes |

## CAD fold 2025 H 120 — ridge_dist_ext (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"alpha": 0.1}` | 0.0913 | mean_daily_ic 0.0222, pooled_spearman 0.0070, topk_mean_y 0.2851, topk_mean_fwd 1.2126 | yes |
| `{"alpha": 1.0}` | 0.0897 |  |  |
| `{"alpha": 10.0}` | 0.0834 |  |  |
| `{"alpha": 100.0}` | 0.0804 |  |  |

## CAD fold 2025 H 120 — ridge_lmfemae (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"alpha": 0.1}` | 0.0937 | mean_daily_ic 0.0151, pooled_spearman -0.0001, topk_mean_y 1.0472, topk_mean_fwd 0.3697 | yes |
| `{"alpha": 1.0}` | 0.0920 |  |  |
| `{"alpha": 10.0}` | 0.0865 |  |  |
| `{"alpha": 100.0}` | 0.0840 |  |  |

## CAD fold 2025 H 120 — ridge_lvol (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"alpha": 0.1}` | 0.6140 | mean_daily_ic 0.6010, pooled_spearman 0.5596, topk_mean_y -2.7446, topk_mean_fwd 4.1930 | yes |
| `{"alpha": 1.0}` | 0.6127 |  |  |
| `{"alpha": 10.0}` | 0.6082 |  |  |
| `{"alpha": 100.0}` | 0.6062 |  |  |

## CAD fold 2025 H 120 — xgb_tb_bin (select pr_auc)

| config | val pr_auc | test (selected only) | selected |
|---|---|---|---|
| `{"max_depth": 3}` | 0.7509 |  |  |
| `{"max_depth": 5}` | 0.7664 | pr_auc 0.8059, auc 0.5711, logloss 0.5980, prior_logloss 0.5988, test_rate 0.7626, train_rate 0.6126, top_decile_precision 0.8570, top_decile_lift 1.1238, topk_mean_y 0.8945, topk_mean_fwd 1.1893 | yes |

## CAD fold 2026 H 70 — lgb_huber_dist_ext (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | -0.0152 | mean_daily_ic -0.0012, pooled_spearman 0.0039, topk_mean_y 0.5173, topk_mean_fwd 0.0045 | yes |

## CAD fold 2026 H 70 — lgb_huber_lmfemae (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | -0.0097 | mean_daily_ic -0.0233, pooled_spearman -0.0184, topk_mean_y 0.6760, topk_mean_fwd 0.0402 | yes |

## CAD fold 2026 H 70 — lgb_huber_lvol (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.8804 | mean_daily_ic 0.8945, pooled_spearman 0.8805, topk_mean_y -2.9748, topk_mean_fwd -0.0569 | yes |

## CAD fold 2026 H 70 — ridge_dist_ext (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"alpha": 0.1}` | 0.0264 | mean_daily_ic 0.0790, pooled_spearman 0.0869, topk_mean_y 0.6703, topk_mean_fwd -0.1371 | yes |
| `{"alpha": 1.0}` | 0.0259 |  |  |
| `{"alpha": 10.0}` | 0.0238 |  |  |
| `{"alpha": 100.0}` | 0.0227 |  |  |

## CAD fold 2026 H 70 — ridge_lmfemae (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"alpha": 0.1}` | 0.0248 | mean_daily_ic 0.0740, pooled_spearman 0.0878, topk_mean_y 0.6895, topk_mean_fwd 0.0880 | yes |
| `{"alpha": 1.0}` | 0.0244 |  |  |
| `{"alpha": 10.0}` | 0.0229 |  |  |
| `{"alpha": 100.0}` | 0.0221 |  |  |

## CAD fold 2026 H 70 — ridge_lvol (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"alpha": 0.1}` | 0.6012 | mean_daily_ic 0.6362, pooled_spearman 0.6163, topk_mean_y -3.1058, topk_mean_fwd 0.0365 | yes |
| `{"alpha": 1.0}` | 0.6005 |  |  |
| `{"alpha": 10.0}` | 0.5977 |  |  |
| `{"alpha": 100.0}` | 0.5956 |  |  |

## CAD fold 2026 H 70 — xgb_tb_bin (select pr_auc)

| config | val pr_auc | test (selected only) | selected |
|---|---|---|---|
| `{"max_depth": 3}` | 0.6960 |  |  |
| `{"max_depth": 5}` | 0.6967 | pr_auc 0.6110, auc 0.4947, logloss 0.6695, prior_logloss 0.6691, test_rate 0.6122, train_rate 0.5870, top_decile_precision 0.6161, top_decile_lift 1.0064, topk_mean_y 0.6066, topk_mean_fwd 0.1985 | yes |

## CAD fold 2026 H 120 — lgb_huber_dist_ext (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.0393 | mean_daily_ic 0.0080, pooled_spearman 0.0014, topk_mean_y 0.7503, topk_mean_fwd -0.1827 | yes |

## CAD fold 2026 H 120 — lgb_huber_lmfemae (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.0022 | mean_daily_ic -0.0061, pooled_spearman -0.0156, topk_mean_y -1.4877, topk_mean_fwd -0.1241 | yes |

## CAD fold 2026 H 120 — lgb_huber_lvol (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.8893 | mean_daily_ic 0.8929, pooled_spearman 0.8807, topk_mean_y -3.1001, topk_mean_fwd 0.0878 | yes |

## CAD fold 2026 H 120 — ridge_dist_ext (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"alpha": 0.1}` | 0.0489 | mean_daily_ic 0.1656, pooled_spearman 0.1671, topk_mean_y 0.6590, topk_mean_fwd -0.1388 | yes |
| `{"alpha": 1.0}` | 0.0486 |  |  |
| `{"alpha": 10.0}` | 0.0474 |  |  |
| `{"alpha": 100.0}` | 0.0470 |  |  |

## CAD fold 2026 H 120 — ridge_lmfemae (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"alpha": 0.1}` | 0.0557 | mean_daily_ic 0.1360, pooled_spearman 0.1443, topk_mean_y 0.5364, topk_mean_fwd -0.0335 | yes |
| `{"alpha": 1.0}` | 0.0554 |  |  |
| `{"alpha": 10.0}` | 0.0540 |  |  |
| `{"alpha": 100.0}` | 0.0534 |  |  |

## CAD fold 2026 H 120 — ridge_lvol (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"alpha": 0.1}` | 0.6182 | mean_daily_ic 0.6271, pooled_spearman 0.6096, topk_mean_y -3.0708, topk_mean_fwd 0.0277 | yes |
| `{"alpha": 1.0}` | 0.6172 |  |  |
| `{"alpha": 10.0}` | 0.6138 |  |  |
| `{"alpha": 100.0}` | 0.6116 |  |  |

## CAD fold 2026 H 120 — xgb_tb_bin (select pr_auc)

| config | val pr_auc | test (selected only) | selected |
|---|---|---|---|
| `{"max_depth": 3}` | 0.7534 |  |  |
| `{"max_depth": 5}` | 0.7597 | pr_auc 0.7030, auc 0.5350, logloss 0.6302, prior_logloss 0.6319, test_rate 0.6860, train_rate 0.6194, top_decile_precision 0.6970, top_decile_lift 1.0160, topk_mean_y 0.8072, topk_mean_fwd 0.1613 | yes |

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
