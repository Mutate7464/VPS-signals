# P2-ML tune summary — 2026_12_05

Source: `reports/p2ml_tune_2026_12_03.jsonl`

## CAD fold 2019 H 70 — base_rvol (select pr_auc)

| config | val pr_auc | test (selected only) | selected |
|---|---|---|---|
| `{"cols": [78, 77]}` | 0.0816 | pr_auc 0.0957, auc 0.5003, logloss 0.2690, prior_logloss 0.2694, test_rate 0.0761, train_rate 0.0831, top_decile_precision 0.1235, top_decile_lift 1.6229, topk_mean_y 0.2362, topk_mean_fwd 0.0204 | yes |

## CAD fold 2019 H 70 — base_volreg (select pr_auc)

| config | val pr_auc | test (selected only) | selected |
|---|---|---|---|
| `{"cols": [57, 91]}` | 0.5317 | pr_auc 0.4278, auc 0.5537, logloss 0.6683, prior_logloss 0.6673, test_rate 0.3839, train_rate 0.3583, top_decile_precision 0.4441, top_decile_lift 1.1569, topk_mean_y 0.5126, topk_mean_fwd 0.0696 | yes |

## CAD fold 2019 H 70 — lgb_huber_vnr (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.0319 | mean_daily_ic 0.1811, pooled_spearman 0.1459, topk_mean_y 0.4219, topk_mean_fwd 0.0093 | yes |

## CAD fold 2019 H 70 — lgb_tb (select logloss)

| config | val logloss | test (selected only) | selected |
|---|---|---|---|
| `{"min_child_samples": 2000, "num_leaves": 15, "reg_lambda": 10.0}` | 0.9932 |  |  |
| `{"min_child_samples": 2000, "num_leaves": 63, "reg_lambda": 10.0}` | 0.9939 |  |  |
| `{"min_child_samples": 500, "num_leaves": 15, "reg_lambda": 10.0}` | 0.9930 | logloss 0.9389, prior_logloss 0.9750, accuracy 0.5250, majority_acc 0.5375, ovr_auc_macro 0.6100 | yes |
| `{"min_child_samples": 500, "num_leaves": 63, "reg_lambda": 10.0}` | 0.9934 |  |  |

## CAD fold 2019 H 70 — lgb_xs (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.1002 | mean_daily_ic 0.1419, pooled_spearman 0.1420, topk_mean_y 0.4869, topk_mean_fwd -0.0204 | yes |

## CAD fold 2019 H 70 — ridge_vnr (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"alpha": 0.1}` | -0.0475 | mean_daily_ic 0.1010, pooled_spearman 0.0359, topk_mean_y -0.5232, topk_mean_fwd 0.1312 | yes |
| `{"alpha": 1.0}` | -0.0479 |  |  |
| `{"alpha": 10.0}` | -0.0484 |  |  |
| `{"alpha": 100.0}` | -0.0488 |  |  |

## CAD fold 2019 H 70 — ridge_xs (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"alpha": 100}` | -0.0094 | mean_daily_ic 0.0936, pooled_spearman 0.0924, topk_mean_y 0.4147, topk_mean_fwd -0.0449 | yes |
| `{"alpha": 1}` | -0.0100 |  |  |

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

## CAD fold 2019 H 120 — base_rvol (select pr_auc)

| config | val pr_auc | test (selected only) | selected |
|---|---|---|---|
| `{"cols": [78, 77]}` | 0.0868 | pr_auc 0.1400, auc 0.5193, logloss 0.3594, prior_logloss 0.3604, test_rate 0.1157, train_rate 0.0954, top_decile_precision 0.1733, top_decile_lift 1.4988, topk_mean_y 0.2965, topk_mean_fwd 0.0564 | yes |

## CAD fold 2019 H 120 — base_volreg (select pr_auc)

| config | val pr_auc | test (selected only) | selected |
|---|---|---|---|
| `{"cols": [57, 91]}` | 0.5393 | pr_auc 0.5407, auc 0.5398, logloss 0.7430, prior_logloss 0.7345, test_rate 0.5159, train_rate 0.3734, top_decile_precision 0.5353, top_decile_lift 1.0375, topk_mean_y 0.6583, topk_mean_fwd -0.0250 | yes |

## CAD fold 2019 H 120 — lgb_huber_vnr (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.1231 | mean_daily_ic 0.0815, pooled_spearman 0.0531, topk_mean_y 4.1095, topk_mean_fwd 0.0008 | yes |

## CAD fold 2019 H 120 — lgb_tb (select logloss)

| config | val logloss | test (selected only) | selected |
|---|---|---|---|
| `{"min_child_samples": 2000, "num_leaves": 15, "reg_lambda": 10.0}` | 1.0371 |  |  |
| `{"min_child_samples": 2000, "num_leaves": 63, "reg_lambda": 10.0}` | 1.0400 |  |  |
| `{"min_child_samples": 500, "num_leaves": 15, "reg_lambda": 10.0}` | 1.0361 | logloss 0.9835, prior_logloss 1.0167, accuracy 0.5027, majority_acc 0.5069, ovr_auc_macro 0.6022 | yes |
| `{"min_child_samples": 500, "num_leaves": 63, "reg_lambda": 10.0}` | 1.0387 |  |  |

## CAD fold 2019 H 120 — lgb_xs (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.1828 | mean_daily_ic 0.1154, pooled_spearman 0.1133, topk_mean_y 0.4749, topk_mean_fwd -0.0505 | yes |

## CAD fold 2019 H 120 — ridge_vnr (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"alpha": 0.1}` | -0.0323 | mean_daily_ic 0.0688, pooled_spearman 0.0285, topk_mean_y -8.5935, topk_mean_fwd 0.0327 | yes |
| `{"alpha": 1.0}` | -0.0327 |  |  |
| `{"alpha": 10.0}` | -0.0340 |  |  |
| `{"alpha": 100.0}` | -0.0346 |  |  |

## CAD fold 2019 H 120 — ridge_xs (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"alpha": 100}` | -0.0281 |  |  |
| `{"alpha": 1}` | -0.0256 | mean_daily_ic 0.1300, pooled_spearman 0.1298, topk_mean_y 0.5147, topk_mean_fwd 0.0555 | yes |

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

## CAD fold 2023 H 70 — base_rvol (select pr_auc)

| config | val pr_auc | test (selected only) | selected |
|---|---|---|---|
| `{"cols": [78, 77]}` | 0.0543 | pr_auc 0.0728, auc 0.5085, logloss 0.2061, prior_logloss 0.2067, test_rate 0.0500, train_rate 0.0826, top_decile_precision 0.0913, top_decile_lift 1.8251, topk_mean_y 0.2374, topk_mean_fwd 0.1126 | yes |

## CAD fold 2023 H 70 — base_volreg (select pr_auc)

| config | val pr_auc | test (selected only) | selected |
|---|---|---|---|
| `{"cols": [57, 91]}` | 0.6360 | pr_auc 0.3509, auc 0.5617, logloss 0.6207, prior_logloss 0.6232, test_rate 0.3057, train_rate 0.3640, top_decile_precision 0.3811, top_decile_lift 1.2468, topk_mean_y 0.4697, topk_mean_fwd 0.0623 | yes |

## CAD fold 2023 H 70 — lgb_huber_vnr (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | -0.0413 | mean_daily_ic 0.0519, pooled_spearman 0.0193, topk_mean_y 8.3458, topk_mean_fwd 0.0794 | yes |

## CAD fold 2023 H 70 — lgb_tb (select logloss)

| config | val logloss | test (selected only) | selected |
|---|---|---|---|
| `{"min_child_samples": 2000, "num_leaves": 15, "reg_lambda": 10.0}` | 1.0099 |  |  |
| `{"min_child_samples": 2000, "num_leaves": 63, "reg_lambda": 10.0}` | 1.0074 | logloss 0.9870, prior_logloss 1.0176, accuracy 0.4455, majority_acc 0.4540, ovr_auc_macro 0.5889 | yes |
| `{"min_child_samples": 500, "num_leaves": 15, "reg_lambda": 10.0}` | 1.0100 |  |  |
| `{"min_child_samples": 500, "num_leaves": 63, "reg_lambda": 10.0}` | 1.0079 |  |  |

## CAD fold 2023 H 70 — lgb_xs (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.0882 | mean_daily_ic 0.0542, pooled_spearman 0.0497, topk_mean_y 0.4284, topk_mean_fwd -0.0113 | yes |

## CAD fold 2023 H 70 — ridge_vnr (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"alpha": 0.1}` | -0.0513 | mean_daily_ic 0.0013, pooled_spearman -0.0880, topk_mean_y -0.2115, topk_mean_fwd 0.0085 | yes |
| `{"alpha": 1.0}` | -0.0517 |  |  |
| `{"alpha": 10.0}` | -0.0524 |  |  |
| `{"alpha": 100.0}` | -0.0529 |  |  |

## CAD fold 2023 H 70 — ridge_xs (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"alpha": 100}` | 0.0277 |  |  |
| `{"alpha": 1}` | 0.0280 | mean_daily_ic 0.0185, pooled_spearman 0.0178, topk_mean_y 0.5583, topk_mean_fwd 0.0948 | yes |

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

## CAD fold 2023 H 120 — base_rvol (select pr_auc)

| config | val pr_auc | test (selected only) | selected |
|---|---|---|---|
| `{"cols": [78, 77]}` | 0.0493 | pr_auc 0.0924, auc 0.5150, logloss 0.2395, prior_logloss 0.2405, test_rate 0.0622, train_rate 0.0960, top_decile_precision 0.1151, top_decile_lift 1.8495, topk_mean_y 0.3131, topk_mean_fwd 0.2182 | yes |

## CAD fold 2023 H 120 — base_volreg (select pr_auc)

| config | val pr_auc | test (selected only) | selected |
|---|---|---|---|
| `{"cols": [57, 91]}` | 0.7639 | pr_auc 0.3715, auc 0.5621, logloss 0.6335, prior_logloss 0.6358, test_rate 0.3189, train_rate 0.3861, top_decile_precision 0.4059, top_decile_lift 1.2728, topk_mean_y 0.4596, topk_mean_fwd 0.0218 | yes |

## CAD fold 2023 H 120 — lgb_huber_vnr (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | -0.0517 | mean_daily_ic 0.0393, pooled_spearman 0.0126, topk_mean_y 11.9929, topk_mean_fwd 0.1038 | yes |

## CAD fold 2023 H 120 — lgb_tb (select logloss)

| config | val logloss | test (selected only) | selected |
|---|---|---|---|
| `{"min_child_samples": 2000, "num_leaves": 15, "reg_lambda": 10.0}` | 1.0828 |  |  |
| `{"min_child_samples": 2000, "num_leaves": 63, "reg_lambda": 10.0}` | 1.0794 | logloss 1.0451, prior_logloss 1.0698, accuracy 0.4281, majority_acc 0.4427, ovr_auc_macro 0.5849 | yes |
| `{"min_child_samples": 500, "num_leaves": 15, "reg_lambda": 10.0}` | 1.0825 |  |  |
| `{"min_child_samples": 500, "num_leaves": 63, "reg_lambda": 10.0}` | 1.0802 |  |  |

## CAD fold 2023 H 120 — lgb_xs (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.1579 | mean_daily_ic 0.0253, pooled_spearman 0.0265, topk_mean_y 0.5419, topk_mean_fwd 0.0540 | yes |

## CAD fold 2023 H 120 — ridge_vnr (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"alpha": 0.1}` | -0.0813 | mean_daily_ic 0.0437, pooled_spearman -0.0750, topk_mean_y 1.8242, topk_mean_fwd 0.0503 | yes |
| `{"alpha": 1.0}` | -0.0821 |  |  |
| `{"alpha": 10.0}` | -0.0844 |  |  |
| `{"alpha": 100.0}` | -0.0853 |  |  |

## CAD fold 2023 H 120 — ridge_xs (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"alpha": 100}` | 0.0178 | mean_daily_ic 0.0348, pooled_spearman 0.0353, topk_mean_y 0.5825, topk_mean_fwd 0.1352 | yes |
| `{"alpha": 1}` | 0.0177 |  |  |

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

## USD fold 2019 H 70 — base_rvol (select pr_auc)

| config | val pr_auc | test (selected only) | selected |
|---|---|---|---|
| `{"cols": [78, 77]}` | 0.0347 | pr_auc 0.0464, auc 0.5228, logloss 0.1605, prior_logloss 0.1606, test_rate 0.0370, train_rate 0.0253, top_decile_precision 0.0540, top_decile_lift 1.4625, topk_mean_y 0.1550, topk_mean_fwd 0.0752 | yes |

## USD fold 2019 H 70 — base_volreg (select pr_auc)

| config | val pr_auc | test (selected only) | selected |
|---|---|---|---|
| `{"cols": [57, 91]}` | 0.5155 | pr_auc 0.3600, auc 0.5212, logloss 0.6506, prior_logloss 0.6429, test_rate 0.3371, train_rate 0.3788, top_decile_precision 0.3947, top_decile_lift 1.1709, topk_mean_y 0.4050, topk_mean_fwd 0.0558 | yes |

## USD fold 2019 H 70 — lgb_huber_vnr (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.0228 | mean_daily_ic 0.0638, pooled_spearman -0.0129, topk_mean_y -2.6145, topk_mean_fwd -0.1127 | yes |

## USD fold 2019 H 70 — lgb_tb (select logloss)

| config | val logloss | test (selected only) | selected |
|---|---|---|---|
| `{"min_child_samples": 2000, "num_leaves": 15, "reg_lambda": 10.0}` | 0.9452 |  |  |
| `{"min_child_samples": 2000, "num_leaves": 63, "reg_lambda": 10.0}` | 0.9457 |  |  |
| `{"min_child_samples": 500, "num_leaves": 15, "reg_lambda": 10.0}` | 0.9451 | logloss 0.8905, prior_logloss 0.9233, accuracy 0.5635, majority_acc 0.5743, ovr_auc_macro 0.6100 | yes |
| `{"min_child_samples": 500, "num_leaves": 63, "reg_lambda": 10.0}` | 0.9455 |  |  |

## USD fold 2019 H 70 — lgb_xs (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.0423 | mean_daily_ic 0.0170, pooled_spearman 0.0183, topk_mean_y 0.2454, topk_mean_fwd -0.1337 | yes |

## USD fold 2019 H 70 — ridge_vnr (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"alpha": 0.1}` | 0.0076 | mean_daily_ic 0.0133, pooled_spearman -0.1001, topk_mean_y -4.7086, topk_mean_fwd -0.1457 | yes |
| `{"alpha": 1.0}` | 0.0071 |  |  |
| `{"alpha": 10.0}` | 0.0050 |  |  |
| `{"alpha": 100.0}` | 0.0039 |  |  |

## USD fold 2019 H 70 — ridge_xs (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"alpha": 100}` | -0.0315 |  |  |
| `{"alpha": 1}` | -0.0301 | mean_daily_ic -0.0119, pooled_spearman -0.0165, topk_mean_y 0.4124, topk_mean_fwd -0.0500 | yes |

## USD fold 2019 H 70 — xgb_rvol (select pr_auc)

| config | val pr_auc | test (selected only) | selected |
|---|---|---|---|
| `{"max_depth": 3}` | 0.1762 |  |  |
| `{"max_depth": 5}` | 0.1806 | pr_auc 0.1483, auc 0.7425, logloss 0.1478, prior_logloss 0.1606, test_rate 0.0370, train_rate 0.0253, top_decile_precision 0.1310, top_decile_lift 3.5444, topk_mean_y 0.4700, topk_mean_fwd 0.4512 | yes |

## USD fold 2019 H 70 — xgb_volreg (select pr_auc)

| config | val pr_auc | test (selected only) | selected |
|---|---|---|---|
| `{"max_depth": 3}` | 0.6334 |  |  |
| `{"max_depth": 5}` | 0.6456 | pr_auc 0.4678, auc 0.6458, logloss 0.6216, prior_logloss 0.6429, test_rate 0.3371, train_rate 0.3788, top_decile_precision 0.5416, top_decile_lift 1.6065, topk_mean_y 0.6500, topk_mean_fwd 0.0714 | yes |

## USD fold 2019 H 120 — base_rvol (select pr_auc)

| config | val pr_auc | test (selected only) | selected |
|---|---|---|---|
| `{"cols": [78, 77]}` | 0.0349 | pr_auc 0.0718, auc 0.5260, logloss 0.2375, prior_logloss 0.2379, test_rate 0.0596, train_rate 0.0298, top_decile_precision 0.0825, top_decile_lift 1.3838, topk_mean_y 0.2250, topk_mean_fwd 0.2375 | yes |

## USD fold 2019 H 120 — base_volreg (select pr_auc)

| config | val pr_auc | test (selected only) | selected |
|---|---|---|---|
| `{"cols": [57, 91]}` | 0.5288 | pr_auc 0.4775, auc 0.5122, logloss 0.7230, prior_logloss 0.7032, test_rate 0.4762, train_rate 0.4022, top_decile_precision 0.4413, top_decile_lift 0.9268, topk_mean_y 0.7100, topk_mean_fwd 0.0188 | yes |

## USD fold 2019 H 120 — lgb_huber_vnr (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.0669 | mean_daily_ic 0.0491, pooled_spearman -0.0334, topk_mean_y -2.5746, topk_mean_fwd 0.0131 | yes |

## USD fold 2019 H 120 — lgb_tb (select logloss)

| config | val logloss | test (selected only) | selected |
|---|---|---|---|
| `{"min_child_samples": 2000, "num_leaves": 15, "reg_lambda": 10.0}` | 0.9962 |  |  |
| `{"min_child_samples": 2000, "num_leaves": 63, "reg_lambda": 10.0}` | 0.9952 | logloss 0.9459, prior_logloss 0.9783, accuracy 0.5231, majority_acc 0.5401, ovr_auc_macro 0.5938 | yes |
| `{"min_child_samples": 500, "num_leaves": 15, "reg_lambda": 10.0}` | 0.9963 |  |  |
| `{"min_child_samples": 500, "num_leaves": 63, "reg_lambda": 10.0}` | 0.9957 |  |  |

## USD fold 2019 H 120 — lgb_xs (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.0595 | mean_daily_ic 0.0246, pooled_spearman 0.0219, topk_mean_y 0.4150, topk_mean_fwd -0.0943 | yes |

## USD fold 2019 H 120 — ridge_vnr (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"alpha": 0.1}` | -0.0030 | mean_daily_ic 0.0176, pooled_spearman -0.0958, topk_mean_y -0.6795, topk_mean_fwd -0.0850 | yes |
| `{"alpha": 1.0}` | -0.0041 |  |  |
| `{"alpha": 10.0}` | -0.0075 |  |  |
| `{"alpha": 100.0}` | -0.0091 |  |  |

## USD fold 2019 H 120 — ridge_xs (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"alpha": 100}` | -0.0258 |  |  |
| `{"alpha": 1}` | -0.0222 | mean_daily_ic -0.0104, pooled_spearman -0.0161, topk_mean_y 0.6863, topk_mean_fwd 0.2180 | yes |

## USD fold 2019 H 120 — xgb_rvol (select pr_auc)

| config | val pr_auc | test (selected only) | selected |
|---|---|---|---|
| `{"max_depth": 3}` | 0.2271 |  |  |
| `{"max_depth": 5}` | 0.2303 | pr_auc 0.1883, auc 0.7052, logloss 0.2304, prior_logloss 0.2379, test_rate 0.0596, train_rate 0.0298, top_decile_precision 0.1813, top_decile_lift 3.0406, topk_mean_y 0.6400, topk_mean_fwd 0.4752 | yes |

## USD fold 2019 H 120 — xgb_volreg (select pr_auc)

| config | val pr_auc | test (selected only) | selected |
|---|---|---|---|
| `{"max_depth": 3}` | 0.6187 |  |  |
| `{"max_depth": 5}` | 0.6306 | pr_auc 0.5968, auc 0.6591, logloss 0.7000, prior_logloss 0.7032, test_rate 0.4762, train_rate 0.4022, top_decile_precision 0.6300, top_decile_lift 1.3229, topk_mean_y 0.7400, topk_mean_fwd 0.0788 | yes |

## USD fold 2023 H 70 — base_rvol (select pr_auc)

| config | val pr_auc | test (selected only) | selected |
|---|---|---|---|
| `{"cols": [78, 77]}` | 0.0363 | pr_auc 0.0338, auc 0.5426, logloss 0.1228, prior_logloss 0.1232, test_rate 0.0267, train_rate 0.0300, top_decile_precision 0.0402, top_decile_lift 1.5079, topk_mean_y 0.1162, topk_mean_fwd 0.1518 | yes |

## USD fold 2023 H 70 — base_volreg (select pr_auc)

| config | val pr_auc | test (selected only) | selected |
|---|---|---|---|
| `{"cols": [57, 91]}` | 0.5950 | pr_auc 0.3134, auc 0.5675, logloss 0.6014, prior_logloss 0.6042, test_rate 0.2610, train_rate 0.3768, top_decile_precision 0.3421, top_decile_lift 1.3109, topk_mean_y 0.5101, topk_mean_fwd 0.0101 | yes |

## USD fold 2023 H 70 — lgb_huber_vnr (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.0103 | mean_daily_ic 0.0405, pooled_spearman 0.0176, topk_mean_y 12.3816, topk_mean_fwd 0.5917 | yes |

## USD fold 2023 H 70 — lgb_tb (select logloss)

| config | val logloss | test (selected only) | selected |
|---|---|---|---|
| `{"min_child_samples": 2000, "num_leaves": 15, "reg_lambda": 10.0}` | 1.0259 |  |  |
| `{"min_child_samples": 2000, "num_leaves": 63, "reg_lambda": 10.0}` | 1.0255 |  |  |
| `{"min_child_samples": 500, "num_leaves": 15, "reg_lambda": 10.0}` | 1.0258 |  |  |
| `{"min_child_samples": 500, "num_leaves": 63, "reg_lambda": 10.0}` | 1.0255 | logloss 0.9257, prior_logloss 0.9498, accuracy 0.5183, majority_acc 0.5178, ovr_auc_macro 0.5970 | yes |

## USD fold 2023 H 70 — lgb_xs (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.0244 | mean_daily_ic 0.0391, pooled_spearman 0.0428, topk_mean_y 0.7776, topk_mean_fwd 0.7229 | yes |

## USD fold 2023 H 70 — ridge_vnr (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"alpha": 0.1}` | -0.0038 |  |  |
| `{"alpha": 1.0}` | -0.0038 |  |  |
| `{"alpha": 10.0}` | -0.0038 |  |  |
| `{"alpha": 100.0}` | -0.0037 | mean_daily_ic 0.0584, pooled_spearman 0.0016, topk_mean_y 4.7510, topk_mean_fwd 0.3799 | yes |

## USD fold 2023 H 70 — ridge_xs (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"alpha": 100}` | 0.0422 |  |  |
| `{"alpha": 1}` | 0.0425 | mean_daily_ic 0.0619, pooled_spearman 0.0614, topk_mean_y 0.5540, topk_mean_fwd 0.2873 | yes |

## USD fold 2023 H 70 — xgb_rvol (select pr_auc)

| config | val pr_auc | test (selected only) | selected |
|---|---|---|---|
| `{"max_depth": 3}` | 0.1400 |  |  |
| `{"max_depth": 5}` | 0.1436 | pr_auc 0.1452, auc 0.7832, logloss 0.1075, prior_logloss 0.1232, test_rate 0.0267, train_rate 0.0300, top_decile_precision 0.1098, top_decile_lift 4.1152, topk_mean_y 0.5859, topk_mean_fwd 0.5053 | yes |

## USD fold 2023 H 70 — xgb_volreg (select pr_auc)

| config | val pr_auc | test (selected only) | selected |
|---|---|---|---|
| `{"max_depth": 3}` | 0.6485 |  |  |
| `{"max_depth": 5}` | 0.6546 | pr_auc 0.4275, auc 0.6640, logloss 0.5587, prior_logloss 0.6042, test_rate 0.2610, train_rate 0.3768, top_decile_precision 0.5219, top_decile_lift 1.9998, topk_mean_y 0.7677, topk_mean_fwd 0.0997 | yes |

## USD fold 2023 H 120 — base_rvol (select pr_auc)

| config | val pr_auc | test (selected only) | selected |
|---|---|---|---|
| `{"cols": [78, 77]}` | 0.0364 | pr_auc 0.0370, auc 0.5381, logloss 0.1319, prior_logloss 0.1322, test_rate 0.0292, train_rate 0.0342, top_decile_precision 0.0419, top_decile_lift 1.4368, topk_mean_y 0.1465, topk_mean_fwd 0.2514 | yes |

## USD fold 2023 H 120 — base_volreg (select pr_auc)

| config | val pr_auc | test (selected only) | selected |
|---|---|---|---|
| `{"cols": [57, 91]}` | 0.6902 | pr_auc 0.3116, auc 0.5602, logloss 0.6203, prior_logloss 0.6219, test_rate 0.2632, train_rate 0.4075, top_decile_precision 0.3442, top_decile_lift 1.3077, topk_mean_y 0.5909, topk_mean_fwd 0.0421 | yes |

## USD fold 2023 H 120 — lgb_huber_vnr (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.0050 | mean_daily_ic 0.0460, pooled_spearman 0.0228, topk_mean_y 16.3920, topk_mean_fwd 0.7922 | yes |

## USD fold 2023 H 120 — lgb_tb (select logloss)

| config | val logloss | test (selected only) | selected |
|---|---|---|---|
| `{"min_child_samples": 2000, "num_leaves": 15, "reg_lambda": 10.0}` | 1.1323 | logloss 0.9710, prior_logloss 1.0007, accuracy 0.5340, majority_acc 0.5328, ovr_auc_macro 0.5943 | yes |
| `{"min_child_samples": 2000, "num_leaves": 63, "reg_lambda": 10.0}` | 1.1353 |  |  |
| `{"min_child_samples": 500, "num_leaves": 15, "reg_lambda": 10.0}` | 1.1328 |  |  |
| `{"min_child_samples": 500, "num_leaves": 63, "reg_lambda": 10.0}` | 1.1349 |  |  |

## USD fold 2023 H 120 — lgb_xs (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | -0.0085 | mean_daily_ic 0.0510, pooled_spearman 0.0515, topk_mean_y 0.7321, topk_mean_fwd 0.8850 | yes |

## USD fold 2023 H 120 — ridge_vnr (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"alpha": 0.1}` | 0.0230 |  |  |
| `{"alpha": 1.0}` | 0.0230 |  |  |
| `{"alpha": 10.0}` | 0.0230 |  |  |
| `{"alpha": 100.0}` | 0.0232 | mean_daily_ic 0.0970, pooled_spearman 0.0509, topk_mean_y 21.5469, topk_mean_fwd 1.2155 | yes |

## USD fold 2023 H 120 — ridge_xs (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"alpha": 100}` | 0.0507 | mean_daily_ic 0.0900, pooled_spearman 0.0875, topk_mean_y 0.5502, topk_mean_fwd 0.4924 | yes |
| `{"alpha": 1}` | 0.0507 |  |  |

## USD fold 2023 H 120 — xgb_rvol (select pr_auc)

| config | val pr_auc | test (selected only) | selected |
|---|---|---|---|
| `{"max_depth": 3}` | 0.1717 |  |  |
| `{"max_depth": 5}` | 0.1736 | pr_auc 0.1829, auc 0.8043, logloss 0.1121, prior_logloss 0.1322, test_rate 0.0292, train_rate 0.0342, top_decile_precision 0.1286, top_decile_lift 4.4100, topk_mean_y 0.7273, topk_mean_fwd 0.7570 | yes |

## USD fold 2023 H 120 — xgb_volreg (select pr_auc)

| config | val pr_auc | test (selected only) | selected |
|---|---|---|---|
| `{"max_depth": 3}` | 0.7028 |  |  |
| `{"max_depth": 5}` | 0.7091 | pr_auc 0.4297, auc 0.6668, logloss 0.5736, prior_logloss 0.6219, test_rate 0.2632, train_rate 0.4075, top_decile_precision 0.5254, top_decile_lift 1.9962, topk_mean_y 0.6616, topk_mean_fwd 0.1308 | yes |

## Controls (validation only, never selected)

- USD fold 2019 H 70 control_ridge_mutant {"alpha": 1.0} val {"mean_daily_ic": 0.9998561192578763, "n_days": 181, "pooled_spearman": 0.9998981957156584, "topk_mean_y": 66.22787671618991, "topk_mean_fwd": 0.66609912013842, "n_picks": 144}
- USD fold 2019 H 70 control_ridge_shuffled {"alpha": 1.0} val {"mean_daily_ic": 0.0038890790227927166, "n_days": 181, "pooled_spearman": -0.0283954706635167, "topk_mean_y": -0.3878339450004407, "topk_mean_fwd": -0.03139887373739233, "n_picks": 144}
- USD fold 2019 H 120 control_ridge_mutant {"alpha": 1.0} val {"mean_daily_ic": 0.9997901693797999, "n_days": 131, "pooled_spearman": 0.9998229245101188, "topk_mean_y": 106.53119402665358, "topk_mean_fwd": 1.2447210819675372, "n_picks": 104}
- USD fold 2019 H 120 control_ridge_shuffled {"alpha": 1.0} val {"mean_daily_ic": -0.026003920946269563, "n_days": 131, "pooled_spearman": -0.041263204477909876, "topk_mean_y": -2.9337602582616875, "topk_mean_fwd": -0.22192432259460196, "n_picks": 104}
- USD fold 2023 H 70 control_ridge_mutant {"alpha": 1.0} val {"mean_daily_ic": 0.9994784493564502, "n_days": 181, "pooled_spearman": 0.9996139236596514, "topk_mean_y": 40.667904721366035, "topk_mean_fwd": 1.2669170466769073, "n_picks": 144}
- USD fold 2023 H 70 control_ridge_shuffled {"alpha": 1.0} val {"mean_daily_ic": 0.015326492998756831, "n_days": 181, "pooled_spearman": -0.0036030185990439294, "topk_mean_y": 0.22710092996971476, "topk_mean_fwd": 0.00032593607385125425, "n_picks": 144}
- USD fold 2023 H 120 control_ridge_mutant {"alpha": 1.0} val {"mean_daily_ic": 0.9994127525563611, "n_days": 131, "pooled_spearman": 0.9995053052714898, "topk_mean_y": 45.81355854181143, "topk_mean_fwd": 1.028923488007142, "n_picks": 104}
- USD fold 2023 H 120 control_ridge_shuffled {"alpha": 1.0} val {"mean_daily_ic": 0.0014645698067667352, "n_days": 131, "pooled_spearman": 0.038795791134370386, "topk_mean_y": -0.1964171863375948, "topk_mean_fwd": 0.018288624889324777, "n_picks": 104}
- CAD fold 2019 H 70 control_ridge_mutant {"alpha": 1.0} val {"mean_daily_ic": 0.999454845410152, "n_days": 181, "pooled_spearman": 0.9996566589400869, "topk_mean_y": 41.83002210987939, "topk_mean_fwd": 0.9866153063356049, "n_picks": 144}
- CAD fold 2019 H 70 control_ridge_shuffled {"alpha": 1.0} val {"mean_daily_ic": -0.024270834850294683, "n_days": 181, "pooled_spearman": -0.053014712715945246, "topk_mean_y": -0.9181084373138018, "topk_mean_fwd": -0.08966075974684726, "n_picks": 144}
- CAD fold 2019 H 120 control_ridge_mutant {"alpha": 1.0} val {"mean_daily_ic": 0.9992038060183026, "n_days": 131, "pooled_spearman": 0.9994399829986981, "topk_mean_y": 54.9430256990286, "topk_mean_fwd": 1.1933094538175142, "n_picks": 104}
- CAD fold 2019 H 120 control_ridge_shuffled {"alpha": 1.0} val {"mean_daily_ic": -0.04259929042207723, "n_days": 131, "pooled_spearman": -0.0134582272185356, "topk_mean_y": 1.9245372297099004, "topk_mean_fwd": -0.015612926893831732, "n_picks": 104}
- CAD fold 2023 H 70 control_ridge_mutant {"alpha": 1.0} val {"mean_daily_ic": 0.99740154274326, "n_days": 180, "pooled_spearman": 0.9981472702112585, "topk_mean_y": 54.83211495993021, "topk_mean_fwd": 2.3241270543499426, "n_picks": 143}
- CAD fold 2023 H 70 control_ridge_shuffled {"alpha": 1.0} val {"mean_daily_ic": 0.0006494606990609898, "n_days": 180, "pooled_spearman": -0.018543656874207608, "topk_mean_y": -0.1403841698034243, "topk_mean_fwd": -0.0004243070823042751, "n_picks": 143}
- CAD fold 2023 H 120 control_ridge_mutant {"alpha": 1.0} val {"mean_daily_ic": 0.9961438897924456, "n_days": 130, "pooled_spearman": 0.9972733259969614, "topk_mean_y": 68.54039023686381, "topk_mean_fwd": 3.6218608577274582, "n_picks": 103}
- CAD fold 2023 H 120 control_ridge_shuffled {"alpha": 1.0} val {"mean_daily_ic": -0.0019470587506976902, "n_days": 130, "pooled_spearman": -0.012730200404694463, "topk_mean_y": -1.8142209772056745, "topk_mean_fwd": -0.0017307591613255513, "n_picks": 103}
