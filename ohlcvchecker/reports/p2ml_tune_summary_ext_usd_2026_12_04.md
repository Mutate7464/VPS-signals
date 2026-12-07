# P2-ML tune summary — 2026_12_05

Source: `reports/p2ml_ext_usd_2026_12_04.jsonl`

## USD fold 2017 H 70 — lgb_huber_dist_ext (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.0108 | mean_daily_ic 0.0008, pooled_spearman 0.0028, topk_mean_y 0.3837, topk_mean_fwd 0.0474 | yes |

## USD fold 2017 H 70 — lgb_huber_lmfemae (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.0241 | mean_daily_ic -0.0091, pooled_spearman -0.0005, topk_mean_y 1.8377, topk_mean_fwd 0.2533 | yes |

## USD fold 2017 H 70 — lgb_huber_lvol (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.8586 | mean_daily_ic 0.8446, pooled_spearman 0.8027, topk_mean_y -3.0400, topk_mean_fwd 0.2033 | yes |

## USD fold 2017 H 70 — ridge_dist_ext (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"alpha": 0.1}` | -0.0419 |  |  |
| `{"alpha": 1.0}` | -0.0411 |  |  |
| `{"alpha": 10.0}` | -0.0396 |  |  |
| `{"alpha": 100.0}` | -0.0389 | mean_daily_ic 0.0336, pooled_spearman 0.0345, topk_mean_y 0.3694, topk_mean_fwd 0.1080 | yes |

## USD fold 2017 H 70 — ridge_lmfemae (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"alpha": 0.1}` | -0.0422 |  |  |
| `{"alpha": 1.0}` | -0.0418 |  |  |
| `{"alpha": 10.0}` | -0.0409 |  |  |
| `{"alpha": 100.0}` | -0.0404 | mean_daily_ic 0.0321, pooled_spearman 0.0361, topk_mean_y 0.7319, topk_mean_fwd 0.1251 | yes |

## USD fold 2017 H 70 — ridge_lvol (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"alpha": 0.1}` | 0.6892 |  |  |
| `{"alpha": 1.0}` | 0.6896 |  |  |
| `{"alpha": 10.0}` | 0.6900 |  |  |
| `{"alpha": 100.0}` | 0.6901 | mean_daily_ic 0.5667, pooled_spearman 0.5647, topk_mean_y -3.0181, topk_mean_fwd -0.0975 | yes |

## USD fold 2017 H 70 — xgb_meta (select pr_auc)

| config | val pr_auc | test (selected only) | selected |
|---|---|---|---|
| `{"max_depth": 3}` | 0.6876 | pr_auc 0.6665, auc 0.5490, logloss 0.6565, prior_logloss 0.6568, test_rate 0.6413, train_rate 0.5971, top_decile_precision 0.7059, top_decile_lift 1.1007, topk_mean_y 0.7071, topk_mean_fwd 0.0531 | yes |
| `{"max_depth": 5}` | 0.6876 |  |  |

## USD fold 2017 H 70 — xgb_tb_bin (select pr_auc)

| config | val pr_auc | test (selected only) | selected |
|---|---|---|---|
| `{"max_depth": 3}` | 0.6370 |  |  |
| `{"max_depth": 5}` | 0.6372 | pr_auc 0.6877, auc 0.4985, logloss 0.6456, prior_logloss 0.6458, test_rate 0.6892, train_rate 0.5783, top_decile_precision 0.6768, top_decile_lift 0.9820, topk_mean_y 0.7889, topk_mean_fwd 0.2641 | yes |

## USD fold 2017 H 120 — lgb_huber_dist_ext (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.0353 | mean_daily_ic 0.0329, pooled_spearman 0.0350, topk_mean_y 0.5137, topk_mean_fwd 0.0364 | yes |

## USD fold 2017 H 120 — lgb_huber_lmfemae (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.0496 | mean_daily_ic 0.0186, pooled_spearman 0.0225, topk_mean_y 1.6512, topk_mean_fwd 0.3235 | yes |

## USD fold 2017 H 120 — lgb_huber_lvol (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.8762 | mean_daily_ic 0.8506, pooled_spearman 0.7954, topk_mean_y -2.7891, topk_mean_fwd 0.0427 | yes |

## USD fold 2017 H 120 — ridge_dist_ext (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"alpha": 0.1}` | -0.0452 |  |  |
| `{"alpha": 1.0}` | -0.0444 |  |  |
| `{"alpha": 10.0}` | -0.0430 |  |  |
| `{"alpha": 100.0}` | -0.0425 | mean_daily_ic 0.0425, pooled_spearman 0.0459, topk_mean_y 0.3372, topk_mean_fwd 0.0376 | yes |

## USD fold 2017 H 120 — ridge_lmfemae (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"alpha": 0.1}` | -0.0359 |  |  |
| `{"alpha": 1.0}` | -0.0354 |  |  |
| `{"alpha": 10.0}` | -0.0343 |  |  |
| `{"alpha": 100.0}` | -0.0338 | mean_daily_ic 0.0336, pooled_spearman 0.0395, topk_mean_y 1.0842, topk_mean_fwd 0.2810 | yes |

## USD fold 2017 H 120 — ridge_lvol (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"alpha": 0.1}` | 0.7178 |  |  |
| `{"alpha": 1.0}` | 0.7179 |  |  |
| `{"alpha": 10.0}` | 0.7178 |  |  |
| `{"alpha": 100.0}` | 0.7179 | mean_daily_ic 0.5722, pooled_spearman 0.5627, topk_mean_y -2.7907, topk_mean_fwd -0.2862 | yes |

## USD fold 2017 H 120 — xgb_meta (select pr_auc)

| config | val pr_auc | test (selected only) | selected |
|---|---|---|---|
| `{"max_depth": 3}` | 0.7249 | pr_auc 0.6882, auc 0.5285, logloss 0.6386, prior_logloss 0.6389, test_rate 0.6743, train_rate 0.6141, top_decile_precision 0.7647, top_decile_lift 1.1341, topk_mean_y 0.7121, topk_mean_fwd 0.0876 | yes |
| `{"max_depth": 5}` | 0.7249 |  |  |

## USD fold 2017 H 120 — xgb_tb_bin (select pr_auc)

| config | val pr_auc | test (selected only) | selected |
|---|---|---|---|
| `{"max_depth": 3}` | 0.7845 |  |  |
| `{"max_depth": 5}` | 0.7918 | pr_auc 0.7373, auc 0.5089, logloss 0.6079, prior_logloss 0.6112, test_rate 0.7372, train_rate 0.6113, top_decile_precision 0.7406, top_decile_lift 1.0046, topk_mean_y 0.8342, topk_mean_fwd 0.3097 | yes |

## USD fold 2018 H 70 — lgb_huber_dist_ext (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.0106 | mean_daily_ic -0.0562, pooled_spearman -0.0284, topk_mean_y 0.4597, topk_mean_fwd 0.0431 | yes |

## USD fold 2018 H 70 — lgb_huber_lmfemae (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | -0.0004 | mean_daily_ic -0.0555, pooled_spearman -0.0452, topk_mean_y 0.3552, topk_mean_fwd 0.0206 | yes |

## USD fold 2018 H 70 — lgb_huber_lvol (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.8569 | mean_daily_ic 0.8276, pooled_spearman 0.7498, topk_mean_y -2.4434, topk_mean_fwd -0.1733 | yes |

## USD fold 2018 H 70 — ridge_dist_ext (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"alpha": 0.1}` | 0.0225 |  |  |
| `{"alpha": 1.0}` | 0.0225 |  |  |
| `{"alpha": 10.0}` | 0.0225 | mean_daily_ic -0.0293, pooled_spearman -0.0321, topk_mean_y 0.4962, topk_mean_fwd -0.0571 | yes |
| `{"alpha": 100.0}` | 0.0225 |  |  |

## USD fold 2018 H 70 — ridge_lmfemae (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"alpha": 0.1}` | 0.0181 |  |  |
| `{"alpha": 1.0}` | 0.0181 |  |  |
| `{"alpha": 10.0}` | 0.0182 |  |  |
| `{"alpha": 100.0}` | 0.0182 | mean_daily_ic -0.0304, pooled_spearman -0.0108, topk_mean_y -1.2093, topk_mean_fwd -0.4386 | yes |

## USD fold 2018 H 70 — ridge_lvol (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"alpha": 0.1}` | 0.6049 |  |  |
| `{"alpha": 1.0}` | 0.6058 |  |  |
| `{"alpha": 10.0}` | 0.6072 |  |  |
| `{"alpha": 100.0}` | 0.6077 | mean_daily_ic 0.3447, pooled_spearman 0.3244, topk_mean_y -2.3607, topk_mean_fwd -0.3060 | yes |

## USD fold 2018 H 70 — xgb_meta (select pr_auc)

| config | val pr_auc | test (selected only) | selected |
|---|---|---|---|
| `{"max_depth": 3}` | 0.6807 | pr_auc 0.5357, auc 0.4948, logloss 0.7034, prior_logloss 0.6982, test_rate 0.5343, train_rate 0.5947, top_decile_precision 0.5053, top_decile_lift 0.9456, topk_mean_y 0.5567, topk_mean_fwd 0.0050 | yes |
| `{"max_depth": 5}` | 0.6807 |  |  |

## USD fold 2018 H 70 — xgb_tb_bin (select pr_auc)

| config | val pr_auc | test (selected only) | selected |
|---|---|---|---|
| `{"max_depth": 3}` | 0.6823 |  |  |
| `{"max_depth": 5}` | 0.6927 | pr_auc 0.4850, auc 0.4810, logloss 0.7064, prior_logloss 0.7054, test_rate 0.4948, train_rate 0.5730, top_decile_precision 0.4766, top_decile_lift 0.9631, topk_mean_y 0.4372, topk_mean_fwd -0.3081 | yes |

## USD fold 2018 H 120 — lgb_huber_dist_ext (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.1048 | mean_daily_ic -0.0147, pooled_spearman -0.0179, topk_mean_y 0.5408, topk_mean_fwd -0.0208 | yes |

## USD fold 2018 H 120 — lgb_huber_lmfemae (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.0821 | mean_daily_ic -0.0269, pooled_spearman -0.0371, topk_mean_y 0.4973, topk_mean_fwd -0.0749 | yes |

## USD fold 2018 H 120 — lgb_huber_lvol (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.8678 | mean_daily_ic 0.8467, pooled_spearman 0.7865, topk_mean_y -2.4813, topk_mean_fwd -0.3178 | yes |

## USD fold 2018 H 120 — ridge_dist_ext (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"alpha": 0.1}` | 0.0924 | mean_daily_ic -0.0195, pooled_spearman -0.0982, topk_mean_y 0.6998, topk_mean_fwd -0.3711 | yes |
| `{"alpha": 1.0}` | 0.0921 |  |  |
| `{"alpha": 10.0}` | 0.0915 |  |  |
| `{"alpha": 100.0}` | 0.0913 |  |  |

## USD fold 2018 H 120 — ridge_lmfemae (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"alpha": 0.1}` | 0.0749 | mean_daily_ic -0.0227, pooled_spearman -0.0713, topk_mean_y -0.3594, topk_mean_fwd -0.2342 | yes |
| `{"alpha": 1.0}` | 0.0747 |  |  |
| `{"alpha": 10.0}` | 0.0742 |  |  |
| `{"alpha": 100.0}` | 0.0741 |  |  |

## USD fold 2018 H 120 — ridge_lvol (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"alpha": 0.1}` | 0.6239 |  |  |
| `{"alpha": 1.0}` | 0.6245 |  |  |
| `{"alpha": 10.0}` | 0.6255 |  |  |
| `{"alpha": 100.0}` | 0.6259 | mean_daily_ic 0.3576, pooled_spearman 0.3196, topk_mean_y -2.4268, topk_mean_fwd -0.4134 | yes |

## USD fold 2018 H 120 — xgb_meta (select pr_auc)

| config | val pr_auc | test (selected only) | selected |
|---|---|---|---|
| `{"max_depth": 3}` | 0.7440 | pr_auc 0.5637, auc 0.5398, logloss 0.7166, prior_logloss 0.7163, test_rate 0.5102, train_rate 0.6166, top_decile_precision 0.6105, top_decile_lift 1.1966, topk_mean_y 0.6082, topk_mean_fwd 0.0235 | yes |
| `{"max_depth": 5}` | 0.7440 |  |  |

## USD fold 2018 H 120 — xgb_tb_bin (select pr_auc)

| config | val pr_auc | test (selected only) | selected |
|---|---|---|---|
| `{"max_depth": 3}` | 0.7613 | pr_auc 0.5046, auc 0.4703, logloss 0.7119, prior_logloss 0.7096, test_rate 0.5122, train_rate 0.6026, top_decile_precision 0.5570, top_decile_lift 1.0875, topk_mean_y 0.5879, topk_mean_fwd -0.1380 | yes |
| `{"max_depth": 5}` | 0.7594 |  |  |

## USD fold 2019 H 70 — lgb_huber_dist_ext (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | -0.0217 | mean_daily_ic 0.0290, pooled_spearman 0.0017, topk_mean_y 0.4968, topk_mean_fwd -0.0308 | yes |

## USD fold 2019 H 70 — lgb_huber_lmfemae (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | -0.0412 | mean_daily_ic 0.0299, pooled_spearman 0.0047, topk_mean_y -0.2197, topk_mean_fwd -0.1472 | yes |

## USD fold 2019 H 70 — lgb_huber_lvol (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.8200 | mean_daily_ic 0.8334, pooled_spearman 0.6492, topk_mean_y -2.5238, topk_mean_fwd -0.0875 | yes |

## USD fold 2019 H 70 — ridge_dist_ext (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"alpha": 0.1}` | -0.0188 | mean_daily_ic 0.0139, pooled_spearman -0.0623, topk_mean_y 0.5916, topk_mean_fwd -0.1890 | yes |
| `{"alpha": 1.0}` | -0.0190 |  |  |
| `{"alpha": 10.0}` | -0.0196 |  |  |
| `{"alpha": 100.0}` | -0.0199 |  |  |

## USD fold 2019 H 70 — ridge_lmfemae (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"alpha": 0.1}` | -0.0248 | mean_daily_ic 0.0139, pooled_spearman -0.0502, topk_mean_y -0.7634, topk_mean_fwd -0.2829 | yes |
| `{"alpha": 1.0}` | -0.0249 |  |  |
| `{"alpha": 10.0}` | -0.0253 |  |  |
| `{"alpha": 100.0}` | -0.0256 |  |  |

## USD fold 2019 H 70 — ridge_lvol (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"alpha": 0.1}` | 0.3112 |  |  |
| `{"alpha": 1.0}` | 0.3113 |  |  |
| `{"alpha": 10.0}` | 0.3115 | mean_daily_ic 0.5712, pooled_spearman 0.4104, topk_mean_y -1.8307, topk_mean_fwd -0.4547 | yes |
| `{"alpha": 100.0}` | 0.3115 |  |  |

## USD fold 2019 H 70 — xgb_meta (select pr_auc)

| config | val pr_auc | test (selected only) | selected |
|---|---|---|---|
| `{"max_depth": 3}` | 0.5344 |  |  |
| `{"max_depth": 5}` | 0.5363 | pr_auc 0.6053, auc 0.5071, logloss 0.6755, prior_logloss 0.6757, test_rate 0.5938, train_rate 0.6051, top_decile_precision 0.5932, top_decile_lift 0.9990, topk_mean_y 0.6142, topk_mean_fwd 0.0208 | yes |

## USD fold 2019 H 70 — xgb_tb_bin (select pr_auc)

| config | val pr_auc | test (selected only) | selected |
|---|---|---|---|
| `{"max_depth": 3}` | 0.5224 |  |  |
| `{"max_depth": 5}` | 0.5239 | pr_auc 0.6420, auc 0.5029, logloss 0.6603, prior_logloss 0.6604, test_rate 0.6373, train_rate 0.5864, top_decile_precision 0.6815, top_decile_lift 1.0694, topk_mean_y 0.6200, topk_mean_fwd -0.0599 | yes |

## USD fold 2019 H 120 — lgb_huber_dist_ext (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | -0.0289 | mean_daily_ic 0.0396, pooled_spearman -0.0300, topk_mean_y 0.4539, topk_mean_fwd 0.0827 | yes |

## USD fold 2019 H 120 — lgb_huber_lmfemae (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | -0.0344 | mean_daily_ic 0.0412, pooled_spearman -0.0027, topk_mean_y 0.9851, topk_mean_fwd 0.4263 | yes |

## USD fold 2019 H 120 — lgb_huber_lvol (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.8344 | mean_daily_ic 0.7782, pooled_spearman 0.4778, topk_mean_y -2.4198, topk_mean_fwd -0.2012 | yes |

## USD fold 2019 H 120 — ridge_dist_ext (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"alpha": 0.1}` | -0.0067 | mean_daily_ic 0.0071, pooled_spearman -0.1702, topk_mean_y 0.7620, topk_mean_fwd -0.3979 | yes |
| `{"alpha": 1.0}` | -0.0074 |  |  |
| `{"alpha": 10.0}` | -0.0092 |  |  |
| `{"alpha": 100.0}` | -0.0103 |  |  |

## USD fold 2019 H 120 — ridge_lmfemae (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"alpha": 0.1}` | -0.0125 | mean_daily_ic 0.0083, pooled_spearman -0.1607, topk_mean_y -0.5650, topk_mean_fwd -0.1761 | yes |
| `{"alpha": 1.0}` | -0.0131 |  |  |
| `{"alpha": 10.0}` | -0.0146 |  |  |
| `{"alpha": 100.0}` | -0.0157 |  |  |

## USD fold 2019 H 120 — ridge_lvol (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"alpha": 0.1}` | 0.2879 | mean_daily_ic 0.5485, pooled_spearman 0.2655, topk_mean_y -1.9257, topk_mean_fwd -0.3756 | yes |
| `{"alpha": 1.0}` | 0.2876 |  |  |
| `{"alpha": 10.0}` | 0.2866 |  |  |
| `{"alpha": 100.0}` | 0.2861 |  |  |

## USD fold 2019 H 120 — xgb_meta (select pr_auc)

| config | val pr_auc | test (selected only) | selected |
|---|---|---|---|
| `{"max_depth": 3}` | 0.5974 |  |  |
| `{"max_depth": 5}` | 0.6014 | pr_auc 0.5367, auc 0.4949, logloss 0.7140, prior_logloss 0.7086, test_rate 0.5371, train_rate 0.6305, top_decile_precision 0.5339, top_decile_lift 0.9941, topk_mean_y 0.5787, topk_mean_fwd 0.0106 | yes |

## USD fold 2019 H 120 — xgb_tb_bin (select pr_auc)

| config | val pr_auc | test (selected only) | selected |
|---|---|---|---|
| `{"max_depth": 3}` | 0.5618 |  |  |
| `{"max_depth": 5}` | 0.5801 | pr_auc 0.6054, auc 0.4805, logloss 0.6649, prior_logloss 0.6647, test_rate 0.6186, train_rate 0.6169, top_decile_precision 0.5216, top_decile_lift 0.8431, topk_mean_y 0.6350, topk_mean_fwd 0.0898 | yes |

## USD fold 2020 H 70 — lgb_huber_dist_ext (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.0985 | mean_daily_ic -0.0318, pooled_spearman -0.1010, topk_mean_y 0.4318, topk_mean_fwd 0.1630 | yes |

## USD fold 2020 H 70 — lgb_huber_lmfemae (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.0861 | mean_daily_ic -0.0194, pooled_spearman -0.1012, topk_mean_y 0.7686, topk_mean_fwd 0.4246 | yes |

## USD fold 2020 H 70 — lgb_huber_lvol (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.8725 | mean_daily_ic 0.7869, pooled_spearman 0.3725, topk_mean_y -2.1002, topk_mean_fwd 1.1513 | yes |

## USD fold 2020 H 70 — ridge_dist_ext (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"alpha": 0.1}` | 0.0360 |  |  |
| `{"alpha": 1.0}` | 0.0365 |  |  |
| `{"alpha": 10.0}` | 0.0383 |  |  |
| `{"alpha": 100.0}` | 0.0391 | mean_daily_ic 0.0093, pooled_spearman -0.0919, topk_mean_y 0.1707, topk_mean_fwd 0.7923 | yes |

## USD fold 2020 H 70 — ridge_lmfemae (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"alpha": 0.1}` | 0.0309 |  |  |
| `{"alpha": 1.0}` | 0.0313 |  |  |
| `{"alpha": 10.0}` | 0.0326 |  |  |
| `{"alpha": 100.0}` | 0.0333 | mean_daily_ic 0.0119, pooled_spearman -0.0912, topk_mean_y 1.3990, topk_mean_fwd 1.0329 | yes |

## USD fold 2020 H 70 — ridge_lvol (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"alpha": 0.1}` | 0.5900 | mean_daily_ic 0.6240, pooled_spearman 0.4069, topk_mean_y -2.1803, topk_mean_fwd 1.0289 | yes |
| `{"alpha": 1.0}` | 0.5898 |  |  |
| `{"alpha": 10.0}` | 0.5888 |  |  |
| `{"alpha": 100.0}` | 0.5879 |  |  |

## USD fold 2020 H 70 — xgb_meta (select pr_auc)

| config | val pr_auc | test (selected only) | selected |
|---|---|---|---|
| `{"max_depth": 3}` | 0.6672 | pr_auc 0.6812, auc 0.3844, logloss 0.6156, prior_logloss 0.6124, test_rate 0.7522, train_rate 0.5983, top_decile_precision 0.4760, top_decile_lift 0.6328, topk_mean_y 0.6089, topk_mean_fwd 0.1046 | yes |
| `{"max_depth": 5}` | 0.6647 |  |  |

## USD fold 2020 H 70 — xgb_tb_bin (select pr_auc)

| config | val pr_auc | test (selected only) | selected |
|---|---|---|---|
| `{"max_depth": 3}` | 0.6446 | pr_auc 0.6749, auc 0.4836, logloss 0.6479, prior_logloss 0.6476, test_rate 0.6749, train_rate 0.5856, top_decile_precision 0.7363, top_decile_lift 1.0910, topk_mean_y 0.6517, topk_mean_fwd 0.3542 | yes |
| `{"max_depth": 5}` | 0.6388 |  |  |

## USD fold 2020 H 120 — lgb_huber_dist_ext (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.1589 | mean_daily_ic -0.0163, pooled_spearman -0.1229, topk_mean_y 0.3571, topk_mean_fwd 0.1398 | yes |

## USD fold 2020 H 120 — lgb_huber_lmfemae (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.1504 | mean_daily_ic -0.0054, pooled_spearman -0.1110, topk_mean_y 1.0345, topk_mean_fwd 0.4863 | yes |

## USD fold 2020 H 120 — lgb_huber_lvol (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.8862 | mean_daily_ic 0.7971, pooled_spearman 0.4155, topk_mean_y -1.9993, topk_mean_fwd 3.6037 | yes |

## USD fold 2020 H 120 — ridge_dist_ext (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"alpha": 0.1}` | 0.0694 |  |  |
| `{"alpha": 1.0}` | 0.0707 |  |  |
| `{"alpha": 10.0}` | 0.0749 |  |  |
| `{"alpha": 100.0}` | 0.0771 | mean_daily_ic -0.0017, pooled_spearman -0.0590, topk_mean_y 0.1359, topk_mean_fwd 1.1455 | yes |

## USD fold 2020 H 120 — ridge_lmfemae (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"alpha": 0.1}` | 0.0583 |  |  |
| `{"alpha": 1.0}` | 0.0595 |  |  |
| `{"alpha": 10.0}` | 0.0632 |  |  |
| `{"alpha": 100.0}` | 0.0651 | mean_daily_ic 0.0052, pooled_spearman -0.0560, topk_mean_y 1.9793, topk_mean_fwd 1.7864 | yes |

## USD fold 2020 H 120 — ridge_lvol (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"alpha": 0.1}` | 0.5972 | mean_daily_ic 0.6373, pooled_spearman 0.4324, topk_mean_y -2.3255, topk_mean_fwd 2.6937 | yes |
| `{"alpha": 1.0}` | 0.5972 |  |  |
| `{"alpha": 10.0}` | 0.5966 |  |  |
| `{"alpha": 100.0}` | 0.5962 |  |  |

## USD fold 2020 H 120 — xgb_meta (select pr_auc)

| config | val pr_auc | test (selected only) | selected |
|---|---|---|---|
| `{"max_depth": 3}` | 0.7167 |  |  |
| `{"max_depth": 5}` | 0.7179 | pr_auc 0.7649, auc 0.4386, logloss 0.5834, prior_logloss 0.5606, test_rate 0.8221, train_rate 0.6254, top_decile_precision 0.6154, top_decile_lift 0.7485, topk_mean_y 0.7263, topk_mean_fwd 0.1330 | yes |

## USD fold 2020 H 120 — xgb_tb_bin (select pr_auc)

| config | val pr_auc | test (selected only) | selected |
|---|---|---|---|
| `{"max_depth": 3}` | 0.6790 |  |  |
| `{"max_depth": 5}` | 0.6878 | pr_auc 0.7517, auc 0.4921, logloss 0.6032, prior_logloss 0.6102, test_rate 0.7294, train_rate 0.6207, top_decile_precision 0.8738, top_decile_lift 1.1980, topk_mean_y 0.7960, topk_mean_fwd 1.3019 | yes |

## USD fold 2021 H 70 — lgb_huber_dist_ext (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | -0.0269 | mean_daily_ic 0.0809, pooled_spearman 0.0505, topk_mean_y 0.4587, topk_mean_fwd -0.0030 | yes |

## USD fold 2021 H 70 — lgb_huber_lmfemae (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | -0.0356 | mean_daily_ic 0.0780, pooled_spearman 0.0320, topk_mean_y 0.2490, topk_mean_fwd -0.0161 | yes |

## USD fold 2021 H 70 — lgb_huber_lvol (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.7555 | mean_daily_ic 0.8818, pooled_spearman 0.8081, topk_mean_y -2.5809, topk_mean_fwd 0.0108 | yes |

## USD fold 2021 H 70 — ridge_dist_ext (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"alpha": 0.1}` | 0.0288 |  |  |
| `{"alpha": 1.0}` | 0.0288 |  |  |
| `{"alpha": 10.0}` | 0.0288 |  |  |
| `{"alpha": 100.0}` | 0.0291 | mean_daily_ic 0.0850, pooled_spearman 0.0820, topk_mean_y 0.3761, topk_mean_fwd 0.1727 | yes |

## USD fold 2021 H 70 — ridge_lmfemae (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"alpha": 0.1}` | 0.0354 | mean_daily_ic 0.0879, pooled_spearman 0.0898, topk_mean_y 1.0384, topk_mean_fwd 0.0467 | yes |
| `{"alpha": 1.0}` | 0.0354 |  |  |
| `{"alpha": 10.0}` | 0.0352 |  |  |
| `{"alpha": 100.0}` | 0.0353 |  |  |

## USD fold 2021 H 70 — ridge_lvol (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"alpha": 0.1}` | 0.6224 | mean_daily_ic 0.6354, pooled_spearman 0.6172, topk_mean_y -2.8452, topk_mean_fwd 0.3512 | yes |
| `{"alpha": 1.0}` | 0.6217 |  |  |
| `{"alpha": 10.0}` | 0.6187 |  |  |
| `{"alpha": 100.0}` | 0.6166 |  |  |

## USD fold 2021 H 70 — xgb_meta (select pr_auc)

| config | val pr_auc | test (selected only) | selected |
|---|---|---|---|
| `{"max_depth": 3}` | 0.7156 | pr_auc 0.5744, auc 0.5066, logloss 0.6853, prior_logloss 0.6853, test_rate 0.5702, train_rate 0.6015, top_decile_precision 0.5814, top_decile_lift 1.0197, topk_mean_y 0.5960, topk_mean_fwd 0.0337 | yes |
| `{"max_depth": 5}` | 0.7147 |  |  |

## USD fold 2021 H 70 — xgb_tb_bin (select pr_auc)

| config | val pr_auc | test (selected only) | selected |
|---|---|---|---|
| `{"max_depth": 3}` | 0.6227 | pr_auc 0.5861, auc 0.4802, logloss 0.6752, prior_logloss 0.6751, test_rate 0.5957, train_rate 0.5825, top_decile_precision 0.5820, top_decile_lift 0.9771, topk_mean_y 0.5650, topk_mean_fwd 0.0666 | yes |
| `{"max_depth": 5}` | 0.5914 |  |  |

## USD fold 2021 H 120 — lgb_huber_dist_ext (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | -0.0685 | mean_daily_ic 0.1209, pooled_spearman 0.0607, topk_mean_y 0.4894, topk_mean_fwd -0.0977 | yes |

## USD fold 2021 H 120 — lgb_huber_lmfemae (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | -0.0433 | mean_daily_ic 0.1271, pooled_spearman 0.0851, topk_mean_y -0.6413, topk_mean_fwd -0.1901 | yes |

## USD fold 2021 H 120 — lgb_huber_lvol (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.7277 | mean_daily_ic 0.8884, pooled_spearman 0.7724, topk_mean_y -2.5933, topk_mean_fwd -0.1030 | yes |

## USD fold 2021 H 120 — ridge_dist_ext (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"alpha": 0.1}` | -0.0366 |  |  |
| `{"alpha": 1.0}` | -0.0359 |  |  |
| `{"alpha": 10.0}` | -0.0331 |  |  |
| `{"alpha": 100.0}` | -0.0309 | mean_daily_ic 0.0741, pooled_spearman 0.0553, topk_mean_y 0.3591, topk_mean_fwd 0.1507 | yes |

## USD fold 2021 H 120 — ridge_lmfemae (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"alpha": 0.1}` | -0.0229 |  |  |
| `{"alpha": 1.0}` | -0.0223 |  |  |
| `{"alpha": 10.0}` | -0.0201 |  |  |
| `{"alpha": 100.0}` | -0.0184 | mean_daily_ic 0.0774, pooled_spearman 0.0625, topk_mean_y 0.6707, topk_mean_fwd 0.0207 | yes |

## USD fold 2021 H 120 — ridge_lvol (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"alpha": 0.1}` | 0.6261 | mean_daily_ic 0.6396, pooled_spearman 0.6041, topk_mean_y -2.8977, topk_mean_fwd 0.3190 | yes |
| `{"alpha": 1.0}` | 0.6257 |  |  |
| `{"alpha": 10.0}` | 0.6239 |  |  |
| `{"alpha": 100.0}` | 0.6227 |  |  |

## USD fold 2021 H 120 — xgb_meta (select pr_auc)

| config | val pr_auc | test (selected only) | selected |
|---|---|---|---|
| `{"max_depth": 3}` | 0.7148 |  |  |
| `{"max_depth": 5}` | 0.7272 | pr_auc 0.5905, auc 0.5208, logloss 0.6920, prior_logloss 0.6925, test_rate 0.5632, train_rate 0.6225, top_decile_precision 0.7023, top_decile_lift 1.2470, topk_mean_y 0.6364, topk_mean_fwd 0.0415 | yes |

## USD fold 2021 H 120 — xgb_tb_bin (select pr_auc)

| config | val pr_auc | test (selected only) | selected |
|---|---|---|---|
| `{"max_depth": 3}` | 0.6974 | pr_auc 0.6155, auc 0.4850, logloss 0.6621, prior_logloss 0.6602, test_rate 0.6287, train_rate 0.6131, top_decile_precision 0.5899, top_decile_lift 0.9383, topk_mean_y 0.2850, topk_mean_fwd -0.0985 | yes |
| `{"max_depth": 5}` | 0.6615 |  |  |

## USD fold 2022 H 70 — lgb_huber_dist_ext (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.0328 | mean_daily_ic 0.0139, pooled_spearman 0.0063, topk_mean_y 0.6044, topk_mean_fwd 0.0204 | yes |

## USD fold 2022 H 70 — lgb_huber_lmfemae (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.0179 | mean_daily_ic 0.0024, pooled_spearman 0.0048, topk_mean_y 0.5910, topk_mean_fwd 0.0574 | yes |

## USD fold 2022 H 70 — lgb_huber_lvol (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.8855 | mean_daily_ic 0.8992, pooled_spearman 0.8472, topk_mean_y -2.1003, topk_mean_fwd -0.0387 | yes |

## USD fold 2022 H 70 — ridge_dist_ext (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"alpha": 0.1}` | 0.0807 | mean_daily_ic -0.0324, pooled_spearman -0.0062, topk_mean_y 0.5004, topk_mean_fwd -0.1025 | yes |
| `{"alpha": 1.0}` | 0.0805 |  |  |
| `{"alpha": 10.0}` | 0.0799 |  |  |
| `{"alpha": 100.0}` | 0.0793 |  |  |

## USD fold 2022 H 70 — ridge_lmfemae (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"alpha": 0.1}` | 0.0789 | mean_daily_ic -0.0239, pooled_spearman 0.0156, topk_mean_y 0.4712, topk_mean_fwd 0.0740 | yes |
| `{"alpha": 1.0}` | 0.0786 |  |  |
| `{"alpha": 10.0}` | 0.0776 |  |  |
| `{"alpha": 100.0}` | 0.0767 |  |  |

## USD fold 2022 H 70 — ridge_lvol (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"alpha": 0.1}` | 0.6807 |  |  |
| `{"alpha": 1.0}` | 0.6808 |  |  |
| `{"alpha": 10.0}` | 0.6809 | mean_daily_ic 0.6113, pooled_spearman 0.5714, topk_mean_y -2.2168, topk_mean_fwd -0.1316 | yes |
| `{"alpha": 100.0}` | 0.6804 |  |  |

## USD fold 2022 H 70 — xgb_meta (select pr_auc)

| config | val pr_auc | test (selected only) | selected |
|---|---|---|---|
| `{"max_depth": 3}` | 0.6484 |  |  |
| `{"max_depth": 5}` | 0.6614 | pr_auc 0.4350, auc 0.4525, logloss 0.7330, prior_logloss 0.7328, test_rate 0.4597, train_rate 0.6050, top_decile_precision 0.4358, top_decile_lift 0.9479, topk_mean_y 0.4144, topk_mean_fwd -0.0302 | yes |

## USD fold 2022 H 70 — xgb_tb_bin (select pr_auc)

| config | val pr_auc | test (selected only) | selected |
|---|---|---|---|
| `{"max_depth": 3}` | 0.6365 |  |  |
| `{"max_depth": 5}` | 0.6396 | pr_auc 0.4735, auc 0.4823, logloss 0.7202, prior_logloss 0.7192, test_rate 0.4706, train_rate 0.5878, top_decile_precision 0.5270, top_decile_lift 1.1198, topk_mean_y 0.5327, topk_mean_fwd 0.0364 | yes |

## USD fold 2022 H 120 — lgb_huber_dist_ext (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | -0.0206 | mean_daily_ic 0.0259, pooled_spearman 0.0284, topk_mean_y 0.5435, topk_mean_fwd 0.0447 | yes |

## USD fold 2022 H 120 — lgb_huber_lmfemae (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.0111 | mean_daily_ic 0.0203, pooled_spearman 0.0182, topk_mean_y -0.4718, topk_mean_fwd -0.1230 | yes |

## USD fold 2022 H 120 — lgb_huber_lvol (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.9054 | mean_daily_ic 0.9040, pooled_spearman 0.8572, topk_mean_y -2.0931, topk_mean_fwd 0.0057 | yes |

## USD fold 2022 H 120 — ridge_dist_ext (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"alpha": 0.1}` | 0.1092 |  |  |
| `{"alpha": 1.0}` | 0.1092 |  |  |
| `{"alpha": 10.0}` | 0.1093 | mean_daily_ic -0.0077, pooled_spearman 0.0557, topk_mean_y 0.4713, topk_mean_fwd -0.0474 | yes |
| `{"alpha": 100.0}` | 0.1091 |  |  |

## USD fold 2022 H 120 — ridge_lmfemae (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"alpha": 0.1}` | 0.1074 | mean_daily_ic -0.0038, pooled_spearman 0.0677, topk_mean_y 0.1727, topk_mean_fwd -0.0360 | yes |
| `{"alpha": 1.0}` | 0.1074 |  |  |
| `{"alpha": 10.0}` | 0.1073 |  |  |
| `{"alpha": 100.0}` | 0.1069 |  |  |

## USD fold 2022 H 120 — ridge_lvol (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"alpha": 0.1}` | 0.6982 |  |  |
| `{"alpha": 1.0}` | 0.6990 |  |  |
| `{"alpha": 10.0}` | 0.7015 |  |  |
| `{"alpha": 100.0}` | 0.7024 | mean_daily_ic 0.6175, pooled_spearman 0.5867, topk_mean_y -2.2011, topk_mean_fwd -0.1017 | yes |

## USD fold 2022 H 120 — xgb_meta (select pr_auc)

| config | val pr_auc | test (selected only) | selected |
|---|---|---|---|
| `{"max_depth": 3}` | 0.6695 |  |  |
| `{"max_depth": 5}` | 0.6735 | pr_auc 0.4910, auc 0.4984, logloss 0.7255, prior_logloss 0.7255, test_rate 0.4909, train_rate 0.6167, top_decile_precision 0.4202, top_decile_lift 0.8561, topk_mean_y 0.5193, topk_mean_fwd 0.0136 | yes |

## USD fold 2022 H 120 — xgb_tb_bin (select pr_auc)

| config | val pr_auc | test (selected only) | selected |
|---|---|---|---|
| `{"max_depth": 3}` | 0.7345 |  |  |
| `{"max_depth": 5}` | 0.7414 | pr_auc 0.4961, auc 0.5023, logloss 0.7271, prior_logloss 0.7270, test_rate 0.4816, train_rate 0.6115, top_decile_precision 0.5595, top_decile_lift 1.1619, topk_mean_y 0.4774, topk_mean_fwd -0.1889 | yes |

## USD fold 2023 H 70 — lgb_huber_dist_ext (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.0366 | mean_daily_ic 0.0315, pooled_spearman 0.0133, topk_mean_y 0.5315, topk_mean_fwd -0.0340 | yes |

## USD fold 2023 H 70 — lgb_huber_lmfemae (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.0509 | mean_daily_ic 0.0547, pooled_spearman 0.0525, topk_mean_y 1.7043, topk_mean_fwd 0.8886 | yes |

## USD fold 2023 H 70 — lgb_huber_lvol (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.9030 | mean_daily_ic 0.8575, pooled_spearman 0.8455, topk_mean_y -1.7539, topk_mean_fwd 0.0656 | yes |

## USD fold 2023 H 70 — ridge_dist_ext (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"alpha": 0.1}` | -0.0144 |  |  |
| `{"alpha": 1.0}` | -0.0144 |  |  |
| `{"alpha": 10.0}` | -0.0143 |  |  |
| `{"alpha": 100.0}` | -0.0143 | mean_daily_ic 0.0462, pooled_spearman 0.0437, topk_mean_y 0.5226, topk_mean_fwd -0.0484 | yes |

## USD fold 2023 H 70 — ridge_lmfemae (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"alpha": 0.1}` | -0.0041 |  |  |
| `{"alpha": 1.0}` | -0.0040 |  |  |
| `{"alpha": 10.0}` | -0.0038 |  |  |
| `{"alpha": 100.0}` | -0.0036 | mean_daily_ic 0.0482, pooled_spearman 0.0497, topk_mean_y 0.4585, topk_mean_fwd 0.5309 | yes |

## USD fold 2023 H 70 — ridge_lvol (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"alpha": 0.1}` | 0.6218 | mean_daily_ic 0.6035, pooled_spearman 0.5957, topk_mean_y -1.8061, topk_mean_fwd 0.0888 | yes |
| `{"alpha": 1.0}` | 0.6216 |  |  |
| `{"alpha": 10.0}` | 0.6208 |  |  |
| `{"alpha": 100.0}` | 0.6198 |  |  |

## USD fold 2023 H 70 — xgb_meta (select pr_auc)

| config | val pr_auc | test (selected only) | selected |
|---|---|---|---|
| `{"max_depth": 3}` | 0.3410 | pr_auc 0.6046, auc 0.4889, logloss 0.6717, prior_logloss 0.6706, test_rate 0.6060, train_rate 0.6125, top_decile_precision 0.6265, top_decile_lift 1.0338, topk_mean_y 0.6166, topk_mean_fwd 0.0765 | yes |
| `{"max_depth": 5}` | 0.3344 |  |  |

## USD fold 2023 H 70 — xgb_tb_bin (select pr_auc)

| config | val pr_auc | test (selected only) | selected |
|---|---|---|---|
| `{"max_depth": 3}` | 0.3917 |  |  |
| `{"max_depth": 5}` | 0.4122 | pr_auc 0.6103, auc 0.5353, logloss 0.6808, prior_logloss 0.6811, test_rate 0.5793, train_rate 0.5964, top_decile_precision 0.6555, top_decile_lift 1.1316, topk_mean_y 0.8687, topk_mean_fwd 0.5821 | yes |

## USD fold 2023 H 120 — lgb_huber_dist_ext (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.0511 | mean_daily_ic 0.0558, pooled_spearman 0.0076, topk_mean_y 0.5506, topk_mean_fwd -0.0059 | yes |

## USD fold 2023 H 120 — lgb_huber_lmfemae (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.0383 | mean_daily_ic 0.0505, pooled_spearman 0.0171, topk_mean_y 2.5737, topk_mean_fwd 1.1864 | yes |

## USD fold 2023 H 120 — lgb_huber_lvol (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.9112 | mean_daily_ic 0.8678, pooled_spearman 0.8556, topk_mean_y -1.8457, topk_mean_fwd 0.1540 | yes |

## USD fold 2023 H 120 — ridge_dist_ext (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"alpha": 0.1}` | -0.0171 | mean_daily_ic 0.0577, pooled_spearman 0.0422, topk_mean_y 0.4762, topk_mean_fwd 0.0793 | yes |
| `{"alpha": 1.0}` | -0.0175 |  |  |
| `{"alpha": 10.0}` | -0.0189 |  |  |
| `{"alpha": 100.0}` | -0.0201 |  |  |

## USD fold 2023 H 120 — ridge_lmfemae (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"alpha": 0.1}` | -0.0119 | mean_daily_ic 0.0588, pooled_spearman 0.0563, topk_mean_y 1.0924, topk_mean_fwd 0.8398 | yes |
| `{"alpha": 1.0}` | -0.0121 |  |  |
| `{"alpha": 10.0}` | -0.0129 |  |  |
| `{"alpha": 100.0}` | -0.0137 |  |  |

## USD fold 2023 H 120 — ridge_lvol (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"alpha": 0.1}` | 0.6200 | mean_daily_ic 0.6092, pooled_spearman 0.6028, topk_mean_y -1.9076, topk_mean_fwd 0.0691 | yes |
| `{"alpha": 1.0}` | 0.6199 |  |  |
| `{"alpha": 10.0}` | 0.6188 |  |  |
| `{"alpha": 100.0}` | 0.6176 |  |  |

## USD fold 2023 H 120 — xgb_meta (select pr_auc)

| config | val pr_auc | test (selected only) | selected |
|---|---|---|---|
| `{"max_depth": 3}` | 0.3731 | pr_auc 0.6714, auc 0.5081, logloss 0.6443, prior_logloss 0.6430, test_rate 0.6601, train_rate 0.6300, top_decile_precision 0.6926, top_decile_lift 1.0493, topk_mean_y 0.6891, topk_mean_fwd 0.1711 | yes |
| `{"max_depth": 5}` | 0.3671 |  |  |

## USD fold 2023 H 120 — xgb_tb_bin (select pr_auc)

| config | val pr_auc | test (selected only) | selected |
|---|---|---|---|
| `{"max_depth": 3}` | 0.3994 |  |  |
| `{"max_depth": 5}` | 0.4118 | pr_auc 0.6992, auc 0.5608, logloss 0.6502, prior_logloss 0.6513, test_rate 0.6447, train_rate 0.6275, top_decile_precision 0.7553, top_decile_lift 1.1715, topk_mean_y 0.9293, topk_mean_fwd 0.6974 | yes |

## USD fold 2024 H 70 — lgb_huber_dist_ext (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.0360 | mean_daily_ic 0.0385, pooled_spearman 0.0326, topk_mean_y 0.4084, topk_mean_fwd 0.0496 | yes |

## USD fold 2024 H 70 — lgb_huber_lmfemae (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.0304 | mean_daily_ic 0.0401, pooled_spearman 0.0325, topk_mean_y 0.7970, topk_mean_fwd 0.1378 | yes |

## USD fold 2024 H 70 — lgb_huber_lvol (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.8525 | mean_daily_ic 0.8646, pooled_spearman 0.8525, topk_mean_y -2.0179, topk_mean_fwd -0.0544 | yes |

## USD fold 2024 H 70 — ridge_dist_ext (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"alpha": 0.1}` | 0.0411 |  |  |
| `{"alpha": 1.0}` | 0.0412 |  |  |
| `{"alpha": 10.0}` | 0.0416 |  |  |
| `{"alpha": 100.0}` | 0.0420 | mean_daily_ic -0.0026, pooled_spearman 0.0031, topk_mean_y 0.4435, topk_mean_fwd 0.0776 | yes |

## USD fold 2024 H 70 — ridge_lmfemae (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"alpha": 0.1}` | 0.0446 |  |  |
| `{"alpha": 1.0}` | 0.0446 |  |  |
| `{"alpha": 10.0}` | 0.0448 |  |  |
| `{"alpha": 100.0}` | 0.0449 | mean_daily_ic -0.0051, pooled_spearman 0.0049, topk_mean_y 1.0929, topk_mean_fwd 0.2216 | yes |

## USD fold 2024 H 70 — ridge_lvol (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"alpha": 0.1}` | 0.6135 | mean_daily_ic 0.6066, pooled_spearman 0.6046, topk_mean_y -2.1643, topk_mean_fwd -0.0852 | yes |
| `{"alpha": 1.0}` | 0.6135 |  |  |
| `{"alpha": 10.0}` | 0.6132 |  |  |
| `{"alpha": 100.0}` | 0.6126 |  |  |

## USD fold 2024 H 70 — xgb_meta (select pr_auc)

| config | val pr_auc | test (selected only) | selected |
|---|---|---|---|
| `{"max_depth": 3}` | 0.5157 |  |  |
| `{"max_depth": 5}` | 0.5174 | pr_auc 0.6253, auc 0.5227, logloss 0.6688, prior_logloss 0.6689, test_rate 0.6114, train_rate 0.5916, top_decile_precision 0.6167, top_decile_lift 1.0087, topk_mean_y 0.6510, topk_mean_fwd 0.0649 | yes |

## USD fold 2024 H 70 — xgb_tb_bin (select pr_auc)

| config | val pr_auc | test (selected only) | selected |
|---|---|---|---|
| `{"max_depth": 3}` | 0.5344 | pr_auc 0.6244, auc 0.5124, logloss 0.6690, prior_logloss 0.6693, test_rate 0.6138, train_rate 0.5810, top_decile_precision 0.6655, top_decile_lift 1.0843, topk_mean_y 0.6550, topk_mean_fwd 0.3314 | yes |
| `{"max_depth": 5}` | 0.5275 |  |  |

## USD fold 2024 H 120 — lgb_huber_dist_ext (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.0480 | mean_daily_ic 0.0689, pooled_spearman 0.0675, topk_mean_y 0.4671, topk_mean_fwd -0.0126 | yes |

## USD fold 2024 H 120 — lgb_huber_lmfemae (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.0360 | mean_daily_ic 0.0483, pooled_spearman 0.0506, topk_mean_y 1.4492, topk_mean_fwd 0.3992 | yes |

## USD fold 2024 H 120 — lgb_huber_lvol (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.8560 | mean_daily_ic 0.8830, pooled_spearman 0.8582, topk_mean_y -1.8847, topk_mean_fwd -0.0779 | yes |

## USD fold 2024 H 120 — ridge_dist_ext (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"alpha": 0.1}` | 0.0459 |  |  |
| `{"alpha": 1.0}` | 0.0464 |  |  |
| `{"alpha": 10.0}` | 0.0492 |  |  |
| `{"alpha": 100.0}` | 0.0522 | mean_daily_ic 0.0173, pooled_spearman 0.0163, topk_mean_y 0.5017, topk_mean_fwd 0.0151 | yes |

## USD fold 2024 H 120 — ridge_lmfemae (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"alpha": 0.1}` | 0.0532 |  |  |
| `{"alpha": 1.0}` | 0.0537 |  |  |
| `{"alpha": 10.0}` | 0.0558 |  |  |
| `{"alpha": 100.0}` | 0.0579 | mean_daily_ic 0.0176, pooled_spearman 0.0188, topk_mean_y 0.9979, topk_mean_fwd 0.2435 | yes |

## USD fold 2024 H 120 — ridge_lvol (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"alpha": 0.1}` | 0.6269 | mean_daily_ic 0.6154, pooled_spearman 0.6065, topk_mean_y -2.0493, topk_mean_fwd -0.1274 | yes |
| `{"alpha": 1.0}` | 0.6269 |  |  |
| `{"alpha": 10.0}` | 0.6266 |  |  |
| `{"alpha": 100.0}` | 0.6259 |  |  |

## USD fold 2024 H 120 — xgb_meta (select pr_auc)

| config | val pr_auc | test (selected only) | selected |
|---|---|---|---|
| `{"max_depth": 3}` | 0.6120 |  |  |
| `{"max_depth": 5}` | 0.6143 | pr_auc 0.6047, auc 0.4923, logloss 0.6705, prior_logloss 0.6705, test_rate 0.6062, train_rate 0.6120, top_decile_precision 0.6123, top_decile_lift 1.0102, topk_mean_y 0.6198, topk_mean_fwd 0.0927 | yes |

## USD fold 2024 H 120 — xgb_tb_bin (select pr_auc)

| config | val pr_auc | test (selected only) | selected |
|---|---|---|---|
| `{"max_depth": 3}` | 0.6583 |  |  |
| `{"max_depth": 5}` | 0.6643 | pr_auc 0.6758, auc 0.5333, logloss 0.6528, prior_logloss 0.6541, test_rate 0.6419, train_rate 0.6134, top_decile_precision 0.7212, top_decile_lift 1.1237, topk_mean_y 0.9400, topk_mean_fwd 0.5900 | yes |

## USD fold 2025 H 70 — lgb_huber_dist_ext (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.0453 | mean_daily_ic 0.0817, pooled_spearman 0.0713, topk_mean_y 0.4650, topk_mean_fwd 0.0222 | yes |

## USD fold 2025 H 70 — lgb_huber_lmfemae (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.0315 | mean_daily_ic 0.0468, pooled_spearman 0.0242, topk_mean_y 1.1478, topk_mean_fwd 0.2881 | yes |

## USD fold 2025 H 70 — lgb_huber_lvol (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.8682 | mean_daily_ic 0.8591, pooled_spearman 0.7707, topk_mean_y -2.7180, topk_mean_fwd 0.2656 | yes |

## USD fold 2025 H 70 — ridge_dist_ext (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"alpha": 0.1}` | 0.0123 |  |  |
| `{"alpha": 1.0}` | 0.0123 |  |  |
| `{"alpha": 10.0}` | 0.0126 |  |  |
| `{"alpha": 100.0}` | 0.0131 | mean_daily_ic 0.0100, pooled_spearman -0.0041, topk_mean_y 0.4262, topk_mean_fwd 0.1716 | yes |

## USD fold 2025 H 70 — ridge_lmfemae (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"alpha": 0.1}` | 0.0117 |  |  |
| `{"alpha": 1.0}` | 0.0117 |  |  |
| `{"alpha": 10.0}` | 0.0119 |  |  |
| `{"alpha": 100.0}` | 0.0122 | mean_daily_ic 0.0063, pooled_spearman -0.0056, topk_mean_y 0.5306, topk_mean_fwd 0.2714 | yes |

## USD fold 2025 H 70 — ridge_lvol (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"alpha": 0.1}` | 0.6063 |  |  |
| `{"alpha": 1.0}` | 0.6066 |  |  |
| `{"alpha": 10.0}` | 0.6075 |  |  |
| `{"alpha": 100.0}` | 0.6080 | mean_daily_ic 0.5793, pooled_spearman 0.5391, topk_mean_y -2.9582, topk_mean_fwd 0.1398 | yes |

## USD fold 2025 H 70 — xgb_meta (select pr_auc)

| config | val pr_auc | test (selected only) | selected |
|---|---|---|---|
| `{"max_depth": 3}` | 0.6856 |  |  |
| `{"max_depth": 5}` | 0.6883 | pr_auc 0.5927, auc 0.5324, logloss 0.6831, prior_logloss 0.6849, test_rate 0.5681, train_rate 0.5906, top_decile_precision 0.6098, top_decile_lift 1.0734, topk_mean_y 0.6564, topk_mean_fwd 0.1247 | yes |

## USD fold 2025 H 70 — xgb_tb_bin (select pr_auc)

| config | val pr_auc | test (selected only) | selected |
|---|---|---|---|
| `{"max_depth": 3}` | 0.6618 |  |  |
| `{"max_depth": 5}` | 0.6648 | pr_auc 0.6335, auc 0.5309, logloss 0.6737, prior_logloss 0.6759, test_rate 0.5937, train_rate 0.5803, top_decile_precision 0.7012, top_decile_lift 1.1812, topk_mean_y 0.8939, topk_mean_fwd 0.7134 | yes |

## USD fold 2025 H 120 — lgb_huber_dist_ext (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.0329 | mean_daily_ic 0.1233, pooled_spearman 0.1329, topk_mean_y 0.3754, topk_mean_fwd 0.0909 | yes |

## USD fold 2025 H 120 — lgb_huber_lmfemae (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.0603 | mean_daily_ic 0.0933, pooled_spearman 0.0991, topk_mean_y 1.5337, topk_mean_fwd 0.2489 | yes |

## USD fold 2025 H 120 — lgb_huber_lvol (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.8804 | mean_daily_ic 0.8747, pooled_spearman 0.8164, topk_mean_y -2.7692, topk_mean_fwd 0.6616 | yes |

## USD fold 2025 H 120 — ridge_dist_ext (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"alpha": 0.1}` | 0.0254 | mean_daily_ic 0.0454, pooled_spearman 0.0253, topk_mean_y 0.3625, topk_mean_fwd 0.3899 | yes |
| `{"alpha": 1.0}` | 0.0252 |  |  |
| `{"alpha": 10.0}` | 0.0233 |  |  |
| `{"alpha": 100.0}` | 0.0206 |  |  |

## USD fold 2025 H 120 — ridge_lmfemae (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"alpha": 0.1}` | 0.0257 | mean_daily_ic 0.0386, pooled_spearman 0.0216, topk_mean_y -0.0198, topk_mean_fwd 0.3140 | yes |
| `{"alpha": 1.0}` | 0.0254 |  |  |
| `{"alpha": 10.0}` | 0.0235 |  |  |
| `{"alpha": 100.0}` | 0.0215 |  |  |

## USD fold 2025 H 120 — ridge_lvol (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"alpha": 0.1}` | 0.5833 |  |  |
| `{"alpha": 1.0}` | 0.5834 |  |  |
| `{"alpha": 10.0}` | 0.5839 |  |  |
| `{"alpha": 100.0}` | 0.5839 | mean_daily_ic 0.5916, pooled_spearman 0.5456, topk_mean_y -3.0098, topk_mean_fwd 0.2712 | yes |

## USD fold 2025 H 120 — xgb_meta (select pr_auc)

| config | val pr_auc | test (selected only) | selected |
|---|---|---|---|
| `{"max_depth": 3}` | 0.7421 |  |  |
| `{"max_depth": 5}` | 0.7450 | pr_auc 0.6781, auc 0.5391, logloss 0.6533, prior_logloss 0.6547, test_rate 0.6410, train_rate 0.6112, top_decile_precision 0.7348, top_decile_lift 1.1464, topk_mean_y 0.7179, topk_mean_fwd 0.2251 | yes |

## USD fold 2025 H 120 — xgb_tb_bin (select pr_auc)

| config | val pr_auc | test (selected only) | selected |
|---|---|---|---|
| `{"max_depth": 3}` | 0.7146 | pr_auc 0.7152, auc 0.5821, logloss 0.6501, prior_logloss 0.6537, test_rate 0.6426, train_rate 0.6134, top_decile_precision 0.8017, top_decile_lift 1.2475, topk_mean_y 0.9242, topk_mean_fwd 1.2792 | yes |
| `{"max_depth": 5}` | 0.7110 |  |  |

## USD fold 2026 H 70 — lgb_huber_dist_ext (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.0863 | mean_daily_ic 0.0460, pooled_spearman 0.0483, topk_mean_y 0.3270, topk_mean_fwd 0.1318 | yes |

## USD fold 2026 H 70 — lgb_huber_lmfemae (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.0820 | mean_daily_ic 0.0451, pooled_spearman 0.0442, topk_mean_y 0.8878, topk_mean_fwd 0.1331 | yes |

## USD fold 2026 H 70 — lgb_huber_lvol (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.8572 | mean_daily_ic 0.8899, pooled_spearman 0.8688, topk_mean_y -2.4215, topk_mean_fwd 0.0253 | yes |

## USD fold 2026 H 70 — ridge_dist_ext (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"alpha": 0.1}` | 0.0034 | mean_daily_ic 0.0199, pooled_spearman 0.0055, topk_mean_y 0.3347, topk_mean_fwd 0.6069 | yes |
| `{"alpha": 1.0}` | 0.0033 |  |  |
| `{"alpha": 10.0}` | 0.0028 |  |  |
| `{"alpha": 100.0}` | 0.0021 |  |  |

## USD fold 2026 H 70 — ridge_lmfemae (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"alpha": 0.1}` | 0.0003 | mean_daily_ic 0.0167, pooled_spearman 0.0101, topk_mean_y 1.1906, topk_mean_fwd 0.2162 | yes |
| `{"alpha": 1.0}` | 0.0002 |  |  |
| `{"alpha": 10.0}` | -0.0000 |  |  |
| `{"alpha": 100.0}` | -0.0004 |  |  |

## USD fold 2026 H 70 — ridge_lvol (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"alpha": 0.1}` | 0.5932 |  |  |
| `{"alpha": 1.0}` | 0.5932 | mean_daily_ic 0.6625, pooled_spearman 0.6359, topk_mean_y -2.5247, topk_mean_fwd 0.2270 | yes |
| `{"alpha": 10.0}` | 0.5932 |  |  |
| `{"alpha": 100.0}` | 0.5930 |  |  |

## USD fold 2026 H 70 — xgb_meta (select pr_auc)

| config | val pr_auc | test (selected only) | selected |
|---|---|---|---|
| `{"max_depth": 3}` | 0.6094 | pr_auc 0.6060, auc 0.4951, logloss 0.6779, prior_logloss 0.6745, test_rate 0.5964, train_rate 0.5993, top_decile_precision 0.6267, top_decile_lift 1.0507, topk_mean_y 0.5537, topk_mean_fwd 0.1383 | yes |
| `{"max_depth": 5}` | 0.6087 |  |  |

## USD fold 2026 H 70 — xgb_tb_bin (select pr_auc)

| config | val pr_auc | test (selected only) | selected |
|---|---|---|---|
| `{"max_depth": 3}` | 0.6029 | pr_auc 0.6422, auc 0.5193, logloss 0.6666, prior_logloss 0.6680, test_rate 0.6154, train_rate 0.5869, top_decile_precision 0.6900, top_decile_lift 1.1213, topk_mean_y 0.8770, topk_mean_fwd 0.3200 | yes |
| `{"max_depth": 5}` | 0.5973 |  |  |

## USD fold 2026 H 120 — lgb_huber_dist_ext (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.1487 | mean_daily_ic 0.0589, pooled_spearman 0.0657, topk_mean_y 0.3228, topk_mean_fwd 0.1003 | yes |

## USD fold 2026 H 120 — lgb_huber_lmfemae (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.1356 | mean_daily_ic 0.0535, pooled_spearman 0.0563, topk_mean_y 1.0421, topk_mean_fwd 0.6589 | yes |

## USD fold 2026 H 120 — lgb_huber_lvol (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.8737 | mean_daily_ic 0.8919, pooled_spearman 0.8700, topk_mean_y -2.5575, topk_mean_fwd 0.1457 | yes |

## USD fold 2026 H 120 — ridge_dist_ext (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"alpha": 0.1}` | 0.0266 | mean_daily_ic 0.0311, pooled_spearman 0.0191, topk_mean_y 0.2589, topk_mean_fwd 0.4675 | yes |
| `{"alpha": 1.0}` | 0.0262 |  |  |
| `{"alpha": 10.0}` | 0.0239 |  |  |
| `{"alpha": 100.0}` | 0.0206 |  |  |

## USD fold 2026 H 120 — ridge_lmfemae (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"alpha": 0.1}` | 0.0252 | mean_daily_ic 0.0323, pooled_spearman 0.0263, topk_mean_y 1.8886, topk_mean_fwd 0.4784 | yes |
| `{"alpha": 1.0}` | 0.0249 |  |  |
| `{"alpha": 10.0}` | 0.0231 |  |  |
| `{"alpha": 100.0}` | 0.0208 |  |  |

## USD fold 2026 H 120 — ridge_lvol (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"alpha": 0.1}` | 0.6333 | mean_daily_ic 0.6527, pooled_spearman 0.6207, topk_mean_y -2.4607, topk_mean_fwd 0.2263 | yes |
| `{"alpha": 1.0}` | 0.6333 |  |  |
| `{"alpha": 10.0}` | 0.6328 |  |  |
| `{"alpha": 100.0}` | 0.6318 |  |  |

## USD fold 2026 H 120 — xgb_meta (select pr_auc)

| config | val pr_auc | test (selected only) | selected |
|---|---|---|---|
| `{"max_depth": 3}` | 0.7116 | pr_auc 0.6549, auc 0.5223, logloss 0.6599, prior_logloss 0.6586, test_rate 0.6312, train_rate 0.6187, top_decile_precision 0.6429, top_decile_lift 1.0185, topk_mean_y 0.6914, topk_mean_fwd 0.0885 | yes |
| `{"max_depth": 5}` | 0.6967 |  |  |

## USD fold 2026 H 120 — xgb_tb_bin (select pr_auc)

| config | val pr_auc | test (selected only) | selected |
|---|---|---|---|
| `{"max_depth": 3}` | 0.6938 | pr_auc 0.7367, auc 0.5651, logloss 0.6284, prior_logloss 0.6344, test_rate 0.6811, train_rate 0.6190, top_decile_precision 0.7853, top_decile_lift 1.1529, topk_mean_y 0.9277, topk_mean_fwd 1.2295 | yes |
| `{"max_depth": 5}` | 0.6805 |  |  |

## Controls (validation only, never selected)

- USD fold 2017 H 70 control_ridge_mutant {"alpha": 1.0} val {"mean_daily_ic": 0.9998430882084413, "n_days": 182, "pooled_spearman": 0.9998785718722114, "topk_mean_y": 51.734084924062095, "topk_mean_fwd": 1.0948871289276414, "n_picks": 144}
- USD fold 2017 H 70 control_ridge_shuffled {"alpha": 1.0} val {"mean_daily_ic": -0.03472633456702928, "n_days": 182, "pooled_spearman": -0.01756088920041821, "topk_mean_y": 5.732529640922116, "topk_mean_fwd": 0.19752415250857464, "n_picks": 144}
- USD fold 2017 H 120 control_ridge_mutant {"alpha": 1.0} val {"mean_daily_ic": 0.9997306681960858, "n_days": 132, "pooled_spearman": 0.9997488409369846, "topk_mean_y": 82.17487080891927, "topk_mean_fwd": 2.2280718985058012, "n_picks": 105}
- USD fold 2017 H 120 control_ridge_shuffled {"alpha": 1.0} val {"mean_daily_ic": -0.011035460804212992, "n_days": 132, "pooled_spearman": -0.03707583700319114, "topk_mean_y": 12.977010371855327, "topk_mean_fwd": 0.34768244259591613, "n_picks": 105}
- USD fold 2018 H 70 control_ridge_mutant {"alpha": 1.0} val {"mean_daily_ic": 0.9999065066372061, "n_days": 181, "pooled_spearman": 0.999941500656681, "topk_mean_y": 57.30634978082445, "topk_mean_fwd": 0.591756430040631, "n_picks": 144}
- USD fold 2018 H 70 control_ridge_shuffled {"alpha": 1.0} val {"mean_daily_ic": 0.0055958851797988755, "n_days": 181, "pooled_spearman": 0.011110622513826154, "topk_mean_y": 9.591667432014624, "topk_mean_fwd": 0.25828597088790656, "n_picks": 144}
- USD fold 2018 H 120 control_ridge_mutant {"alpha": 1.0} val {"mean_daily_ic": 0.9998676498376983, "n_days": 131, "pooled_spearman": 0.9999047883286091, "topk_mean_y": 88.44325160980225, "topk_mean_fwd": 0.9426750579419044, "n_picks": 104}
- USD fold 2018 H 120 control_ridge_shuffled {"alpha": 1.0} val {"mean_daily_ic": -0.058212445253471, "n_days": 131, "pooled_spearman": -0.06466898311480376, "topk_mean_y": 7.0277116581654315, "topk_mean_fwd": 0.20954700245727928, "n_picks": 104}
- USD fold 2019 H 70 control_ridge_mutant {"alpha": 1.0} val {"mean_daily_ic": 0.9998561192578763, "n_days": 181, "pooled_spearman": 0.9998981957156584, "topk_mean_y": 66.22787671618991, "topk_mean_fwd": 0.66609912013842, "n_picks": 144}
- USD fold 2019 H 70 control_ridge_shuffled {"alpha": 1.0} val {"mean_daily_ic": 0.0038890790227927166, "n_days": 181, "pooled_spearman": -0.0283954706635167, "topk_mean_y": -0.3878339450004407, "topk_mean_fwd": -0.03139887373739233, "n_picks": 144}
- USD fold 2019 H 120 control_ridge_mutant {"alpha": 1.0} val {"mean_daily_ic": 0.9997901693797999, "n_days": 131, "pooled_spearman": 0.9998229245101188, "topk_mean_y": 106.53119402665358, "topk_mean_fwd": 1.2447210819675372, "n_picks": 104}
- USD fold 2019 H 120 control_ridge_shuffled {"alpha": 1.0} val {"mean_daily_ic": -0.026003920946269563, "n_days": 131, "pooled_spearman": -0.041263204477909876, "topk_mean_y": -2.9337602582616875, "topk_mean_fwd": -0.22192432259460196, "n_picks": 104}
- USD fold 2020 H 70 control_ridge_mutant {"alpha": 1.0} val {"mean_daily_ic": 0.9998607753451927, "n_days": 182, "pooled_spearman": 0.9999019994587287, "topk_mean_y": 48.62063278092278, "topk_mean_fwd": 0.9192100185900927, "n_picks": 144}
- USD fold 2020 H 70 control_ridge_shuffled {"alpha": 1.0} val {"mean_daily_ic": 0.06173789501690293, "n_days": 182, "pooled_spearman": 0.0714285730339898, "topk_mean_y": -14.024513824221989, "topk_mean_fwd": -0.2392423053679522, "n_picks": 144}
- USD fold 2020 H 120 control_ridge_mutant {"alpha": 1.0} val {"mean_daily_ic": 0.9998432079502424, "n_days": 132, "pooled_spearman": 0.9998862196081716, "topk_mean_y": 61.8502437046596, "topk_mean_fwd": 0.724464181420349, "n_picks": 105}
- USD fold 2020 H 120 control_ridge_shuffled {"alpha": 1.0} val {"mean_daily_ic": 0.007892616341026509, "n_days": 132, "pooled_spearman": 0.004365733723699839, "topk_mean_y": -4.855080038326837, "topk_mean_fwd": -0.2025700268995327, "n_picks": 105}
- USD fold 2021 H 70 control_ridge_mutant {"alpha": 1.0} val {"mean_daily_ic": 0.9996700928397759, "n_days": 183, "pooled_spearman": 0.9998251598857067, "topk_mean_y": 75.63222403690733, "topk_mean_fwd": 3.3928746404318972, "n_picks": 145}
- USD fold 2021 H 70 control_ridge_shuffled {"alpha": 1.0} val {"mean_daily_ic": 0.03640099513170041, "n_days": 183, "pooled_spearman": -0.06705269837995738, "topk_mean_y": 5.1895891707005175, "topk_mean_fwd": 0.518674487212737, "n_picks": 145}
- USD fold 2021 H 120 control_ridge_mutant {"alpha": 1.0} val {"mean_daily_ic": 0.9995743490712897, "n_days": 133, "pooled_spearman": 0.9997036340296719, "topk_mean_y": 112.60424725514538, "topk_mean_fwd": 3.229277125366454, "n_picks": 106}
- USD fold 2021 H 120 control_ridge_shuffled {"alpha": 1.0} val {"mean_daily_ic": -0.006200119254462633, "n_days": 133, "pooled_spearman": -0.0070393656475597815, "topk_mean_y": 6.651954135172209, "topk_mean_fwd": 0.5913603971997838, "n_picks": 106}
- USD fold 2022 H 70 control_ridge_mutant {"alpha": 1.0} val {"mean_daily_ic": 0.9992617138136047, "n_days": 182, "pooled_spearman": 0.9992534113343693, "topk_mean_y": 126.23450454076131, "topk_mean_fwd": 1.1334559180670314, "n_picks": 144}
- USD fold 2022 H 70 control_ridge_shuffled {"alpha": 1.0} val {"mean_daily_ic": 0.00918976704836139, "n_days": 182, "pooled_spearman": -0.022980670032451987, "topk_mean_y": 2.414526669877685, "topk_mean_fwd": 0.07296795357494072, "n_picks": 144}
- USD fold 2022 H 120 control_ridge_mutant {"alpha": 1.0} val {"mean_daily_ic": 0.9994503614462679, "n_days": 132, "pooled_spearman": 0.9994876499870881, "topk_mean_y": 80.19517208281017, "topk_mean_fwd": 1.881213661034902, "n_picks": 105}
- USD fold 2022 H 120 control_ridge_shuffled {"alpha": 1.0} val {"mean_daily_ic": 0.050056989442617196, "n_days": 132, "pooled_spearman": 0.038731632764272175, "topk_mean_y": 2.4684322063411983, "topk_mean_fwd": 0.08339015221932815, "n_picks": 105}
- USD fold 2023 H 70 control_ridge_mutant {"alpha": 1.0} val {"mean_daily_ic": 0.9994784493564502, "n_days": 181, "pooled_spearman": 0.9996139236596514, "topk_mean_y": 40.667904721366035, "topk_mean_fwd": 1.2669170466769073, "n_picks": 144}
- USD fold 2023 H 70 control_ridge_shuffled {"alpha": 1.0} val {"mean_daily_ic": 0.015326492998756831, "n_days": 181, "pooled_spearman": -0.0036030185990439294, "topk_mean_y": 0.22710092996971476, "topk_mean_fwd": 0.00032593607385125425, "n_picks": 144}
- USD fold 2023 H 120 control_ridge_mutant {"alpha": 1.0} val {"mean_daily_ic": 0.9994127525563611, "n_days": 131, "pooled_spearman": 0.9995053052714898, "topk_mean_y": 45.81355854181143, "topk_mean_fwd": 1.028923488007142, "n_picks": 104}
- USD fold 2023 H 120 control_ridge_shuffled {"alpha": 1.0} val {"mean_daily_ic": 0.0014645698067667352, "n_days": 131, "pooled_spearman": 0.038795791134370386, "topk_mean_y": -0.1964171863375948, "topk_mean_fwd": 0.018288624889324777, "n_picks": 104}
- USD fold 2024 H 70 control_ridge_mutant {"alpha": 1.0} val {"mean_daily_ic": 0.9995771282659202, "n_days": 180, "pooled_spearman": 0.9996825697647844, "topk_mean_y": 70.1318204653013, "topk_mean_fwd": 2.5488293860758935, "n_picks": 143}
- USD fold 2024 H 70 control_ridge_shuffled {"alpha": 1.0} val {"mean_daily_ic": 0.013719317428375405, "n_days": 180, "pooled_spearman": 0.018811431962908586, "topk_mean_y": 3.585893457429809, "topk_mean_fwd": 0.2879340610331758, "n_picks": 143}
- USD fold 2024 H 120 control_ridge_mutant {"alpha": 1.0} val {"mean_daily_ic": 0.9995119719709897, "n_days": 130, "pooled_spearman": 0.9995786916528622, "topk_mean_y": 90.17499482978894, "topk_mean_fwd": 3.3581938454248372, "n_picks": 103}
- USD fold 2024 H 120 control_ridge_shuffled {"alpha": 1.0} val {"mean_daily_ic": -0.026175466452403838, "n_days": 130, "pooled_spearman": -0.02463450944185825, "topk_mean_y": -0.12327908167561281, "topk_mean_fwd": 0.15663452835717392, "n_picks": 103}
- USD fold 2025 H 70 control_ridge_mutant {"alpha": 1.0} val {"mean_daily_ic": 0.9997039059926652, "n_days": 182, "pooled_spearman": 0.9997541420290642, "topk_mean_y": 110.4254661930932, "topk_mean_fwd": 3.133639368435575, "n_picks": 144}
- USD fold 2025 H 70 control_ridge_shuffled {"alpha": 1.0} val {"mean_daily_ic": 0.012714174207314317, "n_days": 182, "pooled_spearman": -0.005158448710079195, "topk_mean_y": 3.0894885987250342, "topk_mean_fwd": -0.002022751673292886, "n_picks": 144}
- USD fold 2025 H 120 control_ridge_mutant {"alpha": 1.0} val {"mean_daily_ic": 0.9996444490040168, "n_days": 132, "pooled_spearman": 0.9997092454253428, "topk_mean_y": 182.54847085135324, "topk_mean_fwd": 5.651395697536922, "n_picks": 105}
- USD fold 2025 H 120 control_ridge_shuffled {"alpha": 1.0} val {"mean_daily_ic": 0.050929840772043544, "n_days": 132, "pooled_spearman": 0.05087245977038014, "topk_mean_y": 22.398679113955726, "topk_mean_fwd": 0.18824750226035358, "n_picks": 105}
- USD fold 2026 H 70 control_ridge_mutant {"alpha": 1.0} val {"mean_daily_ic": 0.999665378777482, "n_days": 180, "pooled_spearman": 0.9996991151169544, "topk_mean_y": 68.6778724777115, "topk_mean_fwd": 2.122224696866282, "n_picks": 143}
- USD fold 2026 H 70 control_ridge_shuffled {"alpha": 1.0} val {"mean_daily_ic": 0.01724616832911461, "n_days": 180, "pooled_spearman": -0.01089309671253986, "topk_mean_y": 4.444159871631569, "topk_mean_fwd": 0.1753242276380998, "n_picks": 143}
- USD fold 2026 H 120 control_ridge_mutant {"alpha": 1.0} val {"mean_daily_ic": 0.9995745885190591, "n_days": 130, "pooled_spearman": 0.9996150311631884, "topk_mean_y": 115.76290141726003, "topk_mean_fwd": 4.326966649120294, "n_picks": 103}
- USD fold 2026 H 120 control_ridge_shuffled {"alpha": 1.0} val {"mean_daily_ic": 0.03017667814945501, "n_days": 130, "pooled_spearman": 0.024754273113410045, "topk_mean_y": 6.122980639917179, "topk_mean_fwd": 0.3137135366339562, "n_picks": 103}
