# Phase 2 DoD checks (WI-09 / WI-10 / WI-11 / M4)

features.parquet: 4,443,416 rows x 248 cols

## WI-10 prune + compaction
- noise_* columns in features.parquet: **0** (DoD: 0)
- prune log: 175 candidates -> **N_f = 93** kept (logged); rho_max=0.9
- kept features missing from features.parquet: 3 ['rsi_55', 'rvol_144', 'ema_ratio_233']
- parts-only kept features joined for the rho check: ['rsi_55', 'rvol_144', 'ema_ratio_233']
- max |Spearman rho| among kept features, independent <=2015 sample of 300,000 rows: **0.899** (heat_89 vs heat_144); DoD requires < 0.9: **PASS**

## WI-11 folds + purge
| fold | train_end | purge t1 cutoff | max train t1 (kept) | val start | gap (trading dates) | >=120 | thirds span days (min/max) |
|---|---|---|---|---|---|---|---|
| 2017 | 2015-12-31 | 2015-07-15 | 2015-07-14 | 2016-01-01 | 120 | PASS | 1117/1117 |
| 2018 | 2016-12-31 | 2016-07-14 | 2016-07-13 | 2017-01-01 | 120 | PASS | 1239/1239 |
| 2019 | 2017-12-31 | 2017-07-13 | 2017-07-12 | 2018-01-01 | 120 | PASS | 1360/1361 |
| 2020 | 2018-12-31 | 2018-07-13 | 2018-07-12 | 2019-01-01 | 120 | PASS | 1482/1483 |
| 2021 | 2019-12-31 | 2019-07-15 | 2019-07-12 | 2020-01-01 | 120 | PASS | 1604/1604 |
| 2022 | 2020-12-31 | 2020-07-15 | 2020-07-14 | 2021-01-01 | 120 | PASS | 1726/1726 |
| 2023 | 2021-12-31 | 2021-07-16 | 2021-07-15 | 2022-01-01 | 120 | PASS | 1847/1848 |
| 2024 | 2022-12-31 | 2022-07-14 | 2022-07-13 | 2023-01-01 | 120 | PASS | 1969/1970 |
| 2025 | 2023-12-31 | 2023-07-13 | 2023-07-12 | 2024-01-01 | 120 | PASS | 2091/2091 |
| 2026 | 2024-12-31 | 2024-07-15 | 2024-07-12 | 2025-01-01 | 120 | PASS | 2213/2213 |

Gap rule (DoD): max(train t1) < val start and >=120 trading dates between. Overall: **PASS**
Thirds: each training window split into three by date; spans shown in days (DoD ±1 day). Thirds spans are computed from the thirds recorded in folds.json.
Note: fold 2026 test year is partial (data ends 2026-11-20).

## M4 full-run assert (features.parquet, all rows)
- columns outside manifest+meta+labels+keys: none
- manifest features missing from file (expected: pruned away): 77
- non-numeric / unexpected dtype: [('t1_date', 'timestamp[ns]')]
- columns with inf: none
- max NaN rate: **10.73%** (cmf_233)
- schema_types float32 check: 102 float columns, 0 double columns

## G3 label-derived / full-sample columns in the feature file
- present in features.parquet: ['vol_reg', 'trd_reg'] (must not be kept)
- label metadata (purge key, allowed in file, must not be kept): ['t1_date']
- in prune kept list: none (must be none)
