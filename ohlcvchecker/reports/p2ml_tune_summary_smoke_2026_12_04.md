# P2-ML tune summary — 2026_12_04

Source: `/home/yycuser/.hermes/cache/scratch/p2ml_smoke.jsonl`

## CAD fold 2019 H 70 — lgb_huber_vnr (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"fixed": true}` | 0.0988 | mean_daily_ic 0.1792, pooled_spearman 0.1443 | yes |

## CAD fold 2019 H 70 — lgb_tb (select logloss)

| config | val logloss | test (selected only) | selected |
|---|---|---|---|
| `{"min_child_samples": 2000, "num_leaves": 15, "reg_lambda": 1.0}` | 1.0038 |  |  |
| `{"min_child_samples": 2000, "num_leaves": 15, "reg_lambda": 10.0}` | 1.0042 |  |  |
| `{"min_child_samples": 2000, "num_leaves": 63, "reg_lambda": 1.0}` | 1.0061 |  |  |
| `{"min_child_samples": 2000, "num_leaves": 63, "reg_lambda": 10.0}` | 1.0058 |  |  |
| `{"min_child_samples": 500, "num_leaves": 15, "reg_lambda": 1.0}` | 1.0026 |  |  |
| `{"min_child_samples": 500, "num_leaves": 15, "reg_lambda": 10.0}` | 1.0022 | logloss 0.9413, prior_logloss 0.9751, accuracy 0.5185, majority_acc 0.5375, ovr_auc_macro 0.6070 | yes |
| `{"min_child_samples": 500, "num_leaves": 63, "reg_lambda": 1.0}` | 1.0060 |  |  |
| `{"min_child_samples": 500, "num_leaves": 63, "reg_lambda": 10.0}` | 1.0062 |  |  |

## CAD fold 2019 H 70 — ridge_vnr (select mean_daily_ic)

| config | val mean_daily_ic | test (selected only) | selected |
|---|---|---|---|
| `{"alpha": 0.1}` | -0.0139 | mean_daily_ic 0.0921, pooled_spearman 0.0268 | yes |
| `{"alpha": 1.0}` | -0.0151 |  |  |
| `{"alpha": 10.0}` | -0.0159 |  |  |
| `{"alpha": 100.0}` | -0.0161 |  |  |

## CAD fold 2019 H 70 — xgb_rvol (select pr_auc)

| config | val pr_auc | test (selected only) | selected |
|---|---|---|---|
| `{"max_depth": 3}` | 0.2160 | pr_auc 0.3174, auc 0.7995, logloss 0.2226, prior_logloss 0.2694, test_rate 0.0761, train_rate 0.0829, top_decile_precision 0.3150, top_decile_lift 4.1403 | yes |
| `{"max_depth": 5}` | 0.2099 |  |  |

## CAD fold 2019 H 70 — xgb_volreg (select pr_auc)

| config | val pr_auc | test (selected only) | selected |
|---|---|---|---|
| `{"max_depth": 3}` | 0.6130 |  |  |
| `{"max_depth": 5}` | 0.6153 | pr_auc 0.5503, auc 0.6818, logloss 0.6261, prior_logloss 0.6671, test_rate 0.3839, train_rate 0.3601, top_decile_precision 0.6462, top_decile_lift 1.6835 | yes |

## Controls (validation only, never selected)

- CAD fold 2019 H 70 control_ridge_mutant {"alpha": 1.0} val {"mean_daily_ic": 0.9995769780653938, "n_days": 131, "pooled_spearman": 0.9997189121039644}
- CAD fold 2019 H 70 control_ridge_shuffled {"alpha": 1.0} val {"mean_daily_ic": -0.008307744915347715, "n_days": 131, "pooled_spearman": 0.01146066287743674}
