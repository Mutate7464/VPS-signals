# P2-ML tune summary — 2026_12_05

Source: `reports/p2ml_wf_usd_2026_12_04.jsonl`

## USD fold 2017 H 70 — lgb_huber_vnr (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | -0.0088 | mean_daily_ic 0.0765, pooled_spearman 0.0784, topk_mean_y 6.0046, topk_mean_fwd 0.1942 | yes |

## USD fold 2017 H 70 — lgb_xs (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | -0.0268 | mean_daily_ic 0.0216, pooled_spearman 0.0203, topk_mean_y 0.7234, topk_mean_fwd 0.2325 | yes |

## USD fold 2017 H 70 — xgb_rvol (select pr_auc)

| config | val pr_auc | test (selected only) | selected |
|---|---|---|---|
| `{"max_depth": 3}` | 0.1173 | pr_auc 0.1379, auc 0.8140, logloss 0.0979, prior_logloss 0.1149, test_rate 0.0244, train_rate 0.0258, top_decile_precision 0.1172, top_decile_lift 4.7946, topk_mean_y 0.3668, topk_mean_fwd 0.0968 | yes |
| `{"max_depth": 5}` | 0.1156 |  |  |

## USD fold 2017 H 70 — xgb_volreg (select pr_auc)

| config | val pr_auc | test (selected only) | selected |
|---|---|---|---|
| `{"max_depth": 3}` | 0.4129 |  |  |
| `{"max_depth": 5}` | 0.4160 | pr_auc 0.5854, auc 0.6919, logloss 0.6215, prior_logloss 0.6669, test_rate 0.3843, train_rate 0.4041, top_decile_precision 0.7097, top_decile_lift 1.8469, topk_mean_y 0.8241, topk_mean_fwd 0.0108 | yes |

## USD fold 2017 H 120 — lgb_huber_vnr (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | -0.0237 | mean_daily_ic 0.0623, pooled_spearman 0.0526, topk_mean_y 2.9007, topk_mean_fwd 0.2714 | yes |

## USD fold 2017 H 120 — lgb_xs (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | -0.1054 | mean_daily_ic 0.0927, pooled_spearman 0.0920, topk_mean_y 0.4835, topk_mean_fwd 0.2103 | yes |

## USD fold 2017 H 120 — xgb_rvol (select pr_auc)

| config | val pr_auc | test (selected only) | selected |
|---|---|---|---|
| `{"max_depth": 3}` | 0.1532 | pr_auc 0.1703, auc 0.8279, logloss 0.1021, prior_logloss 0.1241, test_rate 0.0269, train_rate 0.0311, top_decile_precision 0.1418, top_decile_lift 5.2709, topk_mean_y 0.3920, topk_mean_fwd 0.2128 | yes |
| `{"max_depth": 5}` | 0.1502 |  |  |

## USD fold 2017 H 120 — xgb_volreg (select pr_auc)

| config | val pr_auc | test (selected only) | selected |
|---|---|---|---|
| `{"max_depth": 3}` | 0.3831 |  |  |
| `{"max_depth": 5}` | 0.3872 | pr_auc 0.6702, auc 0.7157, logloss 0.6167, prior_logloss 0.6893, test_rate 0.4500, train_rate 0.4261, top_decile_precision 0.8039, top_decile_lift 1.7863, topk_mean_y 0.7839, topk_mean_fwd 0.0784 | yes |

## USD fold 2018 H 70 — lgb_huber_vnr (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.1261 | mean_daily_ic 0.0046, pooled_spearman -0.0668, topk_mean_y 4.3668, topk_mean_fwd 0.0775 | yes |

## USD fold 2018 H 70 — lgb_xs (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.0616 | mean_daily_ic 0.0058, pooled_spearman 0.0075, topk_mean_y 0.7662, topk_mean_fwd 0.2835 | yes |

## USD fold 2018 H 70 — xgb_rvol (select pr_auc)

| config | val pr_auc | test (selected only) | selected |
|---|---|---|---|
| `{"max_depth": 3}` | 0.1291 |  |  |
| `{"max_depth": 5}` | 0.1348 | pr_auc 0.1564, auc 0.8114, logloss 0.1007, prior_logloss 0.1177, test_rate 0.0252, train_rate 0.0256, top_decile_precision 0.1175, top_decile_lift 4.6589, topk_mean_y 0.4824, topk_mean_fwd -0.0116 | yes |

## USD fold 2018 H 70 — xgb_volreg (select pr_auc)

| config | val pr_auc | test (selected only) | selected |
|---|---|---|---|
| `{"max_depth": 3}` | 0.4397 |  |  |
| `{"max_depth": 5}` | 0.4583 | pr_auc 0.6664, auc 0.6771, logloss 0.6701, prior_logloss 0.7284, test_rate 0.5248, train_rate 0.3911, top_decile_precision 0.7118, top_decile_lift 1.3565, topk_mean_y 0.8342, topk_mean_fwd 0.0548 | yes |

## USD fold 2018 H 120 — lgb_huber_vnr (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.2245 | mean_daily_ic 0.0820, pooled_spearman -0.0016, topk_mean_y 2.0630, topk_mean_fwd 0.0694 | yes |

## USD fold 2018 H 120 — lgb_xs (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.1091 | mean_daily_ic 0.0456, pooled_spearman 0.0404, topk_mean_y 0.6345, topk_mean_fwd 0.1948 | yes |

## USD fold 2018 H 120 — xgb_rvol (select pr_auc)

| config | val pr_auc | test (selected only) | selected |
|---|---|---|---|
| `{"max_depth": 3}` | 0.1463 |  |  |
| `{"max_depth": 5}` | 0.1541 | pr_auc 0.1707, auc 0.8159, logloss 0.1052, prior_logloss 0.1251, test_rate 0.0272, train_rate 0.0304, top_decile_precision 0.1289, top_decile_lift 4.7394, topk_mean_y 0.4673, topk_mean_fwd -0.1760 | yes |

## USD fold 2018 H 120 — xgb_volreg (select pr_auc)

| config | val pr_auc | test (selected only) | selected |
|---|---|---|---|
| `{"max_depth": 3}` | 0.4266 |  |  |
| `{"max_depth": 5}` | 0.4374 | pr_auc 0.6421, auc 0.6187, logloss 0.6930, prior_logloss 0.7225, test_rate 0.5522, train_rate 0.4209, top_decile_precision 0.6783, top_decile_lift 1.2284, topk_mean_y 0.6985, topk_mean_fwd 0.0694 | yes |

## USD fold 2019 H 70 — lgb_huber_vnr (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.0228 | mean_daily_ic 0.0638, pooled_spearman -0.0129, topk_mean_y -2.6145, topk_mean_fwd -0.1127 | yes |

## USD fold 2019 H 70 — lgb_xs (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.0423 | mean_daily_ic 0.0170, pooled_spearman 0.0183, topk_mean_y 0.2454, topk_mean_fwd -0.1337 | yes |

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

## USD fold 2019 H 120 — lgb_huber_vnr (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.0669 | mean_daily_ic 0.0491, pooled_spearman -0.0334, topk_mean_y -2.5746, topk_mean_fwd 0.0131 | yes |

## USD fold 2019 H 120 — lgb_xs (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.0595 | mean_daily_ic 0.0246, pooled_spearman 0.0219, topk_mean_y 0.4150, topk_mean_fwd -0.0943 | yes |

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

## USD fold 2020 H 70 — lgb_huber_vnr (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.1365 | mean_daily_ic -0.0286, pooled_spearman -0.0752, topk_mean_y 3.2958, topk_mean_fwd 0.1436 | yes |

## USD fold 2020 H 70 — lgb_xs (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.0508 | mean_daily_ic -0.0428, pooled_spearman -0.0478, topk_mean_y 0.6262, topk_mean_fwd 0.9058 | yes |

## USD fold 2020 H 70 — xgb_rvol (select pr_auc)

| config | val pr_auc | test (selected only) | selected |
|---|---|---|---|
| `{"max_depth": 3}` | 0.1552 | pr_auc 0.1381, auc 0.6291, logloss 0.3039, prior_logloss 0.2958, test_rate 0.0740, train_rate 0.0254, top_decile_precision 0.1512, top_decile_lift 2.0427, topk_mean_y 0.4776, topk_mean_fwd 0.4195 | yes |
| `{"max_depth": 5}` | 0.1552 |  |  |

## USD fold 2020 H 70 — xgb_volreg (select pr_auc)

| config | val pr_auc | test (selected only) | selected |
|---|---|---|---|
| `{"max_depth": 3}` | 0.4955 |  |  |
| `{"max_depth": 5}` | 0.5034 | pr_auc 0.7805, auc 0.8686, logloss 0.4305, prior_logloss 0.6438, test_rate 0.3333, train_rate 0.3917, top_decile_precision 0.9289, top_decile_lift 2.7865, topk_mean_y 0.9552, topk_mean_fwd 0.1130 | yes |

## USD fold 2020 H 120 — lgb_huber_vnr (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.1859 | mean_daily_ic -0.0032, pooled_spearman 0.0203, topk_mean_y 9.5689, topk_mean_fwd 0.5087 | yes |

## USD fold 2020 H 120 — lgb_xs (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.0605 | mean_daily_ic -0.0236, pooled_spearman -0.0157, topk_mean_y 0.8439, topk_mean_fwd 2.1007 | yes |

## USD fold 2020 H 120 — xgb_rvol (select pr_auc)

| config | val pr_auc | test (selected only) | selected |
|---|---|---|---|
| `{"max_depth": 3}` | 0.2035 | pr_auc 0.1636, auc 0.6709, logloss 0.2469, prior_logloss 0.2502, test_rate 0.0630, train_rate 0.0294, top_decile_precision 0.1709, top_decile_lift 2.7127, topk_mean_y 0.5871, topk_mean_fwd 1.4302 | yes |
| `{"max_depth": 5}` | 0.1971 |  |  |

## USD fold 2020 H 120 — xgb_volreg (select pr_auc)

| config | val pr_auc | test (selected only) | selected |
|---|---|---|---|
| `{"max_depth": 3}` | 0.4263 |  |  |
| `{"max_depth": 5}` | 0.4418 | pr_auc 0.7710, auc 0.8726, logloss 0.4155, prior_logloss 0.6445, test_rate 0.3153, train_rate 0.4152, top_decile_precision 0.9141, top_decile_lift 2.8988, topk_mean_y 0.9552, topk_mean_fwd 0.1245 | yes |

## USD fold 2021 H 70 — lgb_huber_vnr (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | -0.0807 | mean_daily_ic 0.1361, pooled_spearman 0.0678, topk_mean_y -0.6064, topk_mean_fwd -0.0391 | yes |

## USD fold 2021 H 70 — lgb_xs (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.0424 | mean_daily_ic -0.0478, pooled_spearman -0.0497, topk_mean_y 0.1885, topk_mean_fwd -0.2065 | yes |

## USD fold 2021 H 70 — xgb_rvol (select pr_auc)

| config | val pr_auc | test (selected only) | selected |
|---|---|---|---|
| `{"max_depth": 3}` | 0.1091 |  |  |
| `{"max_depth": 5}` | 0.1119 | pr_auc 0.0873, auc 0.7362, logloss 0.1157, prior_logloss 0.1188, test_rate 0.0255, train_rate 0.0248, top_decile_precision 0.0943, top_decile_lift 3.6960, topk_mean_y 0.0600, topk_mean_fwd -0.0254 | yes |

## USD fold 2021 H 70 — xgb_volreg (select pr_auc)

| config | val pr_auc | test (selected only) | selected |
|---|---|---|---|
| `{"max_depth": 3}` | 0.8685 | pr_auc 0.6227, auc 0.7410, logloss 0.5718, prior_logloss 0.6536, test_rate 0.3554, train_rate 0.3924, top_decile_precision 0.7513, top_decile_lift 2.1137, topk_mean_y 0.8200, topk_mean_fwd -0.1421 | yes |
| `{"max_depth": 5}` | 0.8670 |  |  |

## USD fold 2021 H 120 — lgb_huber_vnr (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | -0.1330 | mean_daily_ic 0.1383, pooled_spearman 0.0759, topk_mean_y -4.1722, topk_mean_fwd -0.2827 | yes |

## USD fold 2021 H 120 — lgb_xs (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.0572 | mean_daily_ic -0.0007, pooled_spearman -0.0029, topk_mean_y 0.1953, topk_mean_fwd -0.2491 | yes |

## USD fold 2021 H 120 — xgb_rvol (select pr_auc)

| config | val pr_auc | test (selected only) | selected |
|---|---|---|---|
| `{"max_depth": 3}` | 0.1241 |  |  |
| `{"max_depth": 5}` | 0.1495 | pr_auc 0.1150, auc 0.7318, logloss 0.1419, prior_logloss 0.1478, test_rate 0.0337, train_rate 0.0289, top_decile_precision 0.1168, top_decile_lift 3.4645, topk_mean_y 0.0800, topk_mean_fwd -0.1733 | yes |

## USD fold 2021 H 120 — xgb_volreg (select pr_auc)

| config | val pr_auc | test (selected only) | selected |
|---|---|---|---|
| `{"max_depth": 3}` | 0.8978 | pr_auc 0.6655, auc 0.7336, logloss 0.5934, prior_logloss 0.6748, test_rate 0.4036, train_rate 0.4174, top_decile_precision 0.8086, top_decile_lift 2.0034, topk_mean_y 0.7250, topk_mean_fwd -0.0904 | yes |
| `{"max_depth": 5}` | 0.8911 |  |  |

## USD fold 2022 H 70 — lgb_huber_vnr (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.0891 | mean_daily_ic -0.0246, pooled_spearman 0.0118, topk_mean_y 1.5907, topk_mean_fwd 0.0577 | yes |

## USD fold 2022 H 70 — lgb_xs (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | -0.0004 | mean_daily_ic -0.0176, pooled_spearman -0.0212, topk_mean_y 0.5119, topk_mean_fwd -0.0056 | yes |

## USD fold 2022 H 70 — xgb_rvol (select pr_auc)

| config | val pr_auc | test (selected only) | selected |
|---|---|---|---|
| `{"max_depth": 3}` | 0.1002 | pr_auc 0.1293, auc 0.7904, logloss 0.1042, prior_logloss 0.1193, test_rate 0.0255, train_rate 0.0307, top_decile_precision 0.1130, top_decile_lift 4.4296, topk_mean_y 0.3920, topk_mean_fwd 0.0627 | yes |
| `{"max_depth": 5}` | 0.0982 |  |  |

## USD fold 2022 H 70 — xgb_volreg (select pr_auc)

| config | val pr_auc | test (selected only) | selected |
|---|---|---|---|
| `{"max_depth": 3}` | 0.3447 |  |  |
| `{"max_depth": 5}` | 0.3496 | pr_auc 0.5830, auc 0.6621, logloss 0.6537, prior_logloss 0.6840, test_rate 0.4247, train_rate 0.3922, top_decile_precision 0.6797, top_decile_lift 1.6002, topk_mean_y 0.7337, topk_mean_fwd 0.0390 | yes |

## USD fold 2022 H 120 — lgb_huber_vnr (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.1531 | mean_daily_ic -0.0344, pooled_spearman 0.0165, topk_mean_y -0.2119, topk_mean_fwd -0.0269 | yes |

## USD fold 2022 H 120 — lgb_xs (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.0598 | mean_daily_ic -0.0160, pooled_spearman -0.0173, topk_mean_y 0.3408, topk_mean_fwd -0.0440 | yes |

## USD fold 2022 H 120 — xgb_rvol (select pr_auc)

| config | val pr_auc | test (selected only) | selected |
|---|---|---|---|
| `{"max_depth": 3}` | 0.0742 |  |  |
| `{"max_depth": 5}` | 0.0749 | pr_auc 0.1583, auc 0.8015, logloss 0.1083, prior_logloss 0.1273, test_rate 0.0276, train_rate 0.0353, top_decile_precision 0.1262, top_decile_lift 4.5696, topk_mean_y 0.4221, topk_mean_fwd -0.0477 | yes |

## USD fold 2022 H 120 — xgb_volreg (select pr_auc)

| config | val pr_auc | test (selected only) | selected |
|---|---|---|---|
| `{"max_depth": 3}` | 0.1676 | pr_auc 0.5662, auc 0.6890, logloss 0.6200, prior_logloss 0.6741, test_rate 0.3945, train_rate 0.4349, top_decile_precision 0.6516, top_decile_lift 1.6518, topk_mean_y 0.7286, topk_mean_fwd 0.1144 | yes |
| `{"max_depth": 5}` | 0.1669 |  |  |

## USD fold 2023 H 70 — lgb_huber_vnr (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.0103 | mean_daily_ic 0.0405, pooled_spearman 0.0176, topk_mean_y 12.3816, topk_mean_fwd 0.5917 | yes |

## USD fold 2023 H 70 — lgb_xs (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.0244 | mean_daily_ic 0.0391, pooled_spearman 0.0428, topk_mean_y 0.7776, topk_mean_fwd 0.7229 | yes |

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

## USD fold 2023 H 120 — lgb_huber_vnr (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.0050 | mean_daily_ic 0.0460, pooled_spearman 0.0228, topk_mean_y 16.3920, topk_mean_fwd 0.7922 | yes |

## USD fold 2023 H 120 — lgb_xs (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | -0.0085 | mean_daily_ic 0.0510, pooled_spearman 0.0515, topk_mean_y 0.7321, topk_mean_fwd 0.8850 | yes |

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

## USD fold 2024 H 70 — lgb_huber_vnr (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.0076 | mean_daily_ic 0.0551, pooled_spearman 0.0625, topk_mean_y 6.3214, topk_mean_fwd 0.2274 | yes |

## USD fold 2024 H 70 — lgb_xs (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.0031 | mean_daily_ic 0.0481, pooled_spearman 0.0462, topk_mean_y 0.6596, topk_mean_fwd 0.2642 | yes |

## USD fold 2024 H 70 — xgb_rvol (select pr_auc)

| config | val pr_auc | test (selected only) | selected |
|---|---|---|---|
| `{"max_depth": 3}` | 0.1493 | pr_auc 0.1083, auc 0.7452, logloss 0.1114, prior_logloss 0.1227, test_rate 0.0265, train_rate 0.0301, top_decile_precision 0.0909, top_decile_lift 3.4279, topk_mean_y 0.4600, topk_mean_fwd -0.0327 | yes |
| `{"max_depth": 5}` | 0.1473 |  |  |

## USD fold 2024 H 70 — xgb_volreg (select pr_auc)

| config | val pr_auc | test (selected only) | selected |
|---|---|---|---|
| `{"max_depth": 3}` | 0.3504 |  |  |
| `{"max_depth": 5}` | 0.3570 | pr_auc 0.5868, auc 0.6492, logloss 0.6617, prior_logloss 0.6926, test_rate 0.4453, train_rate 0.3938, top_decile_precision 0.6738, top_decile_lift 1.5132, topk_mean_y 0.8550, topk_mean_fwd 0.0210 | yes |

## USD fold 2024 H 120 — lgb_huber_vnr (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | -0.0190 | mean_daily_ic 0.1204, pooled_spearman 0.1226, topk_mean_y 9.0054, topk_mean_fwd 0.3146 | yes |

## USD fold 2024 H 120 — lgb_xs (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.0410 | mean_daily_ic 0.0884, pooled_spearman 0.0888, topk_mean_y 0.7236, topk_mean_fwd 0.4952 | yes |

## USD fold 2024 H 120 — xgb_rvol (select pr_auc)

| config | val pr_auc | test (selected only) | selected |
|---|---|---|---|
| `{"max_depth": 3}` | 0.2222 | pr_auc 0.1511, auc 0.7539, logloss 0.1483, prior_logloss 0.1628, test_rate 0.0383, train_rate 0.0346, top_decile_precision 0.1389, top_decile_lift 3.6253, topk_mean_y 0.5800, topk_mean_fwd 0.1216 | yes |
| `{"max_depth": 5}` | 0.2071 |  |  |

## USD fold 2024 H 120 — xgb_volreg (select pr_auc)

| config | val pr_auc | test (selected only) | selected |
|---|---|---|---|
| `{"max_depth": 3}` | 0.2824 |  |  |
| `{"max_depth": 5}` | 0.2913 | pr_auc 0.6936, auc 0.6548, logloss 0.6824, prior_logloss 0.7188, test_rate 0.5546, train_rate 0.4294, top_decile_precision 0.7918, top_decile_lift 1.4276, topk_mean_y 0.9550, topk_mean_fwd 0.0245 | yes |

## USD fold 2025 H 70 — lgb_huber_vnr (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.0935 | mean_daily_ic 0.0292, pooled_spearman 0.0120, topk_mean_y 7.4028, topk_mean_fwd 0.2513 | yes |

## USD fold 2025 H 70 — lgb_xs (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.0751 | mean_daily_ic 0.0189, pooled_spearman 0.0190, topk_mean_y 0.6510, topk_mean_fwd 0.4384 | yes |

## USD fold 2025 H 70 — xgb_rvol (select pr_auc)

| config | val pr_auc | test (selected only) | selected |
|---|---|---|---|
| `{"max_depth": 3}` | 0.1081 | pr_auc 0.1124, auc 0.7476, logloss 0.1464, prior_logloss 0.1542, test_rate 0.0356, train_rate 0.0297, top_decile_precision 0.1167, top_decile_lift 3.2790, topk_mean_y 0.4697, topk_mean_fwd 0.3554 | yes |
| `{"max_depth": 5}` | 0.1073 |  |  |

## USD fold 2025 H 70 — xgb_volreg (select pr_auc)

| config | val pr_auc | test (selected only) | selected |
|---|---|---|---|
| `{"max_depth": 3}` | 0.5680 |  |  |
| `{"max_depth": 5}` | 0.5756 | pr_auc 0.6473, auc 0.7612, logloss 0.6024, prior_logloss 0.6891, test_rate 0.4307, train_rate 0.3790, top_decile_precision 0.6904, top_decile_lift 1.6030, topk_mean_y 0.7475, topk_mean_fwd 0.0864 | yes |

## USD fold 2025 H 120 — lgb_huber_vnr (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.1496 | mean_daily_ic 0.0721, pooled_spearman 0.0610, topk_mean_y 12.8705, topk_mean_fwd 0.3641 | yes |

## USD fold 2025 H 120 — lgb_xs (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.1144 | mean_daily_ic 0.0228, pooled_spearman 0.0195, topk_mean_y 0.6705, topk_mean_fwd 0.4338 | yes |

## USD fold 2025 H 120 — xgb_rvol (select pr_auc)

| config | val pr_auc | test (selected only) | selected |
|---|---|---|---|
| `{"max_depth": 3}` | 0.0993 | pr_auc 0.1643, auc 0.7581, logloss 0.1663, prior_logloss 0.1766, test_rate 0.0424, train_rate 0.0342, top_decile_precision 0.1539, top_decile_lift 3.6271, topk_mean_y 0.7222, topk_mean_fwd 0.6396 | yes |
| `{"max_depth": 5}` | 0.0966 |  |  |

## USD fold 2025 H 120 — xgb_volreg (select pr_auc)

| config | val pr_auc | test (selected only) | selected |
|---|---|---|---|
| `{"max_depth": 3}` | 0.6231 |  |  |
| `{"max_depth": 5}` | 0.6344 | pr_auc 0.6642, auc 0.7666, logloss 0.5944, prior_logloss 0.6883, test_rate 0.4406, train_rate 0.4079, top_decile_precision 0.7184, top_decile_lift 1.6304, topk_mean_y 0.7576, topk_mean_fwd 0.0964 | yes |

## USD fold 2026 H 70 — lgb_huber_vnr (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.0083 | mean_daily_ic -0.0092, pooled_spearman -0.0154, topk_mean_y -0.7489, topk_mean_fwd 0.0039 | yes |

## USD fold 2026 H 70 — lgb_xs (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.0473 | mean_daily_ic -0.0039, pooled_spearman -0.0036, topk_mean_y 0.7181, topk_mean_fwd 0.2806 | yes |

## USD fold 2026 H 70 — xgb_rvol (select pr_auc)

| config | val pr_auc | test (selected only) | selected |
|---|---|---|---|
| `{"max_depth": 3}` | 0.1311 |  |  |
| `{"max_depth": 5}` | 0.1327 | pr_auc 0.0985, auc 0.7768, logloss 0.1074, prior_logloss 0.1176, test_rate 0.0251, train_rate 0.0293, top_decile_precision 0.0981, top_decile_lift 3.9072, topk_mean_y 0.1803, topk_mean_fwd 0.2694 | yes |

## USD fold 2026 H 70 — xgb_volreg (select pr_auc)

| config | val pr_auc | test (selected only) | selected |
|---|---|---|---|
| `{"max_depth": 3}` | 0.6263 |  |  |
| `{"max_depth": 5}` | 0.6273 | pr_auc 0.6765, auc 0.6902, logloss 0.6670, prior_logloss 0.7176, test_rate 0.4912, train_rate 0.3820, top_decile_precision 0.7888, top_decile_lift 1.6059, topk_mean_y 0.8197, topk_mean_fwd 0.0759 | yes |

## USD fold 2026 H 120 — lgb_huber_vnr (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | -0.0065 | mean_daily_ic -0.0189, pooled_spearman -0.0206, topk_mean_y 13.8640, topk_mean_fwd 0.4000 | yes |

## USD fold 2026 H 120 — lgb_xs (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.0153 | mean_daily_ic -0.0316, pooled_spearman -0.0238, topk_mean_y 0.6474, topk_mean_fwd 0.3114 | yes |

## USD fold 2026 H 120 — xgb_rvol (select pr_auc)

| config | val pr_auc | test (selected only) | selected |
|---|---|---|---|
| `{"max_depth": 3}` | 0.1994 |  |  |
| `{"max_depth": 5}` | 0.2018 | pr_auc 0.1470, auc 0.8091, logloss 0.1243, prior_logloss 0.1380, test_rate 0.0309, train_rate 0.0337, top_decile_precision 0.1386, top_decile_lift 4.4861, topk_mean_y 0.2771, topk_mean_fwd 0.6913 | yes |

## USD fold 2026 H 120 — xgb_volreg (select pr_auc)

| config | val pr_auc | test (selected only) | selected |
|---|---|---|---|
| `{"max_depth": 3}` | 0.6266 |  |  |
| `{"max_depth": 5}` | 0.6271 | pr_auc 0.7674, auc 0.6989, logloss 0.6791, prior_logloss 0.7441, test_rate 0.5925, train_rate 0.4089, top_decile_precision 0.8752, top_decile_lift 1.4770, topk_mean_y 0.9759, topk_mean_fwd 0.1045 | yes |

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
