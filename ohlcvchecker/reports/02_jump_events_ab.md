# >50% daily move: classification and A/B test (H=90, close entry)

Events |ret| > 50%: 658 across 159 symbols.

## Classes

| cls            |   events |
|:---------------|---------:|
| penny          |      167 |
| real_candidate |      244 |
| spike          |      139 |
| split_like     |      108 |

## A/B: Target C outcome by quarantine arm

| arm                    |       n |   P_MFE>=3 |   P_MFE>=8 |   P_MFE>=12 |   P_hit_U3F1 |   P_hit_U8F2 |   mean_MFE_ATR |
|:-----------------------|--------:|-----------:|-----------:|------------:|-------------:|-------------:|---------------:|
| A_all                  | 4335078 |     0.7170 |     0.3215 |      0.1495 |       0.2949 |       0.2118 |        56.3418 |
| B_quarantine_artifacts | 4319861 |     0.7173 |     0.3211 |      0.1489 |       0.2950 |       0.2117 |        55.8674 |
| C_exclude_all_50pct    | 4307555 |     0.7174 |     0.3205 |      0.1480 |       0.2950 |       0.2115 |        55.9624 |

## Forward profile: real-candidate events vs other bars

| group                                           |       n |   P_MFE>=3 |   SE_P>=3 |   P_MFE>=8 |   median_MFE_ATR |   P_preATR>=3 |
|:------------------------------------------------|--------:|-----------:|----------:|-----------:|-----------------:|--------------:|
| real_candidate, up >50%                         |     172 |     0.6977 |    0.0350 |     0.4942 |           7.7185 |        0.6977 |
| real_candidate, down >50%                       |      67 |     0.6119 |    0.0595 |     0.2239 |           4.6791 |        0.6119 |
| real_candidate, up >100%                        |      28 |     0.7500 |    0.0818 |     0.5000 |           8.9528 |        0.7500 |
| causal set: >50% not penny/split (incl. spikes) |     378 |     0.5979 |    0.0252 |     0.3624 |           4.8455 |        0.5979 |
| all other bars                                  | 4334426 |     0.7170 |    0.0002 |     0.3215 |           5.4672 |        0.7170 |

## Events by year and class

|   year |   penny |   real_candidate |   spike |   split_like |
|-------:|--------:|-----------------:|--------:|-------------:|
|   2007 |       0 |                3 |       0 |            0 |
|   2008 |      26 |               18 |      21 |           14 |
|   2009 |      34 |               29 |      13 |           10 |
|   2010 |      11 |               10 |       1 |            2 |
|   2011 |       9 |                6 |       5 |            1 |
|   2012 |       5 |               17 |      16 |            7 |
|   2013 |       7 |               12 |      17 |            6 |
|   2014 |      11 |               10 |       7 |           10 |
|   2015 |      10 |                8 |      13 |           22 |
|   2016 |      12 |                8 |       2 |           13 |
|   2017 |       2 |                8 |       1 |            2 |
|   2018 |       2 |                6 |       5 |            1 |
|   2019 |       8 |               13 |       3 |            4 |
|   2020 |      11 |               29 |      11 |            3 |
|   2021 |       4 |               12 |      12 |            3 |
|   2022 |       2 |               11 |       4 |            4 |
|   2023 |       9 |               10 |       5 |            2 |
|   2024 |       1 |               16 |       1 |            0 |
|   2025 |       3 |                8 |       2 |            2 |
|   2026 |       0 |               10 |       0 |            2 |

## Largest real-candidate events (up)

| market   | ticker   | date                |   prev_close |    close |    ret |   ratio | cls            |
|:---------|:---------|:--------------------|-------------:|---------:|-------:|--------:|:---------------|
| CAD      | SCR      | 2023-10-05 00:00:00 |        1.345 |   20.782 | 14.446 |  15.446 | real_candidate |
| USD      | BMNR     | 2025-06-30 00:00:00 |        4.259 |   33.890 |  6.958 |   7.958 | real_candidate |
| USD      | BMNR     | 2012-10-12 00:00:00 |        6.398 |   39.988 |  5.250 |   6.250 | real_candidate |
| USD      | SYRE     | 2023-06-22 00:00:00 |        2.660 |   11.403 |  3.287 |   4.287 | real_candidate |
| USD      | UAL      | 2018-09-10 00:00:00 |       23.650 |   88.090 |  2.725 |   3.725 | real_candidate |
| CAD      | TNZ      | 2009-07-09 00:00:00 |        4.750 |   17.100 |  2.600 |   3.600 | real_candidate |
| CAD      | RFA      | 2026-02-04 00:00:00 |        8.513 |   28.715 |  2.373 |   3.373 | real_candidate |
| CAD      | ELE      | 2009-04-02 00:00:00 |      622.729 | 2075.762 |  2.333 |   3.333 | real_candidate |
| CAD      | HMMC     | 2025-12-02 00:00:00 |        1.230 |    3.960 |  2.220 |   3.220 | real_candidate |
| USD      | BMNR     | 2013-02-11 00:00:00 |       13.996 |   39.988 |  1.857 |   2.857 | real_candidate |
| CAD      | ELE      | 2008-09-18 00:00:00 |     1037.881 | 2906.067 |  1.800 |   2.800 | real_candidate |
| USD      | MRNA     | 2026-08-19 00:00:00 |       62.960 |  174.380 |  1.770 |   2.770 | real_candidate |
| USD      | DRS      | 2007-02-14 00:00:00 |        1.437 |    3.898 |  1.712 |   2.712 | real_candidate |
| CAD      | PMET     | 2016-06-07 00:00:00 |        3.000 |    7.950 |  1.650 |   2.650 | real_candidate |
| CAD      | SKE      | 2009-04-28 00:00:00 |        4.000 |   10.000 |  1.500 |   2.500 | real_candidate |

## Summary (screener; descriptive, no trade judgement)

**Normalisation.** Labels are now scaled by ATR(t-1). The event bar's own range no longer inflates the scale. Verified on all 1,174 symbols: 51,991,412 label cells recomputed from raw prices, no mismatches (`scripts/verify_wi04_labels.py`). The old ATR(t) labels are kept at `data/processed/interim/labels_c_atrt_old/`.

**A/B (Target C, H=90, close entry).** Quarantine arms differ from the all-windows arm by at most 0.1 pp on any rate (P(MFE>=3): 71.70% vs 71.73% vs 71.74%; P(MFE>=8): 32.15% vs 32.11% vs 32.05%). The >50% events are 0.6% of windows and do not shift the aggregate.

**Event profile (ATR(t-1) scale, forward 90 bars).**

| Group | n | P(MFE>=3) (95% CI half-width) | P(MFE>=8) | median MFE (ATR) |
|---|---|---|---|---|
| Up >50% (real candidate) | 172 | 0.70 (±0.07) | 0.49 | 7.7 |
| Up >100% | 28 | 0.75 (±0.16) | 0.50 | 9.0 |
| Down >50% (real candidate) | 67 | 0.61 (±0.12) | 0.22 | 4.7 |
| Causal set: >50%, not penny/split (incl. spikes) | 378 | 0.60 (±0.05) | 0.36 | 4.8 |
| All other bars | 4,334,426 | 0.72 | 0.32 | 5.5 |

Reading: up-move events show higher P(MFE>=8) than other bars (49% vs 32%). Down-move events show lower P(MFE>=3) (61% vs 72%). The causal set is lower than other bars at both thresholds. The up-move result is the one that changed when the ATR scale changed.

**Data issues for the human register** (`reports/viz/phase_2_data_issues.html`):
1. 658 events with |return| > 50% across 159 symbols, kept in the dataset.
2. Survivorship: 0 delisted names among 1,174 symbols; all end in 2026.
3. Moves above +100%: 93 events, likely unadjusted actions or bad prints.
4. Penny prices: 167 events with previous close below 1; 7 symbols with minimum close below 0.05.
5. Split ratios not in the classifier list (for example 10/3 and 15x) are classified as real candidates.
6. Spike class uses bars t+1 to t+3. It is a label, not a causal feature.

Caveats: the classifier is heuristic; the split list is a fixed set of ratios; real-candidate counts are small (n=28 to 172), so intervals are wide.
