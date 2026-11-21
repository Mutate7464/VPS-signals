# Phase 0 — Data Audit

Raw: 1,068 symbols (674 USD, 394 CAD), daily bars 2006-10-26 → 2026-11-06. Processed copy at `data/processed/` (zstd parquet, float32). Per-symbol metrics: `reports/phase0_audit_summary.csv`.

## Key numbers

- Usable history (≥250 bars): **1,060/1,068** (8 dropped: short histories).

- Median rows/symbol: USD 5,025 (~20y), CAD 4,551 (~18y).

- Anomalies: zero/neg volume rows 20782, bad OHLC (high<low) 2341, |ret|>50% events 690, calendar gaps >4d 7089.

## 10 least-liquid tickers (candidate exclusions — Gate 1 decision)

| market   | ticker   |   n_rows |   med_dollar_vol |   zero_vol |   big_gap |
|:---------|:---------|---------:|-----------------:|-----------:|----------:|
| CAD      | HMMC     |     3655 |       -139.986   |        891 |        18 |
| USD      | BMNR     |     3479 |          2.79918 |       1609 |       106 |
| CAD      | ECOR     |     3434 |        368.291   |       1492 |         6 |
| USD      | AUGO     |     3831 |        481.104   |       1651 |         4 |
| CAD      | HSLV     |     1565 |       3648       |        493 |         5 |
| CAD      | SDE      |     4755 |       6870.74    |        486 |        38 |
| CAD      | MNO      |     3796 |       7882.17    |        505 |         5 |
| CAD      | ELE      |     4059 |       8269.84    |        848 |        39 |
| CAD      | AFM      |     3924 |       9701.47    |        591 |        22 |
| CAD      | HSTR     |     4593 |      12123.8     |        252 |         4 |

## Liquidity quantiles (median daily dollar volume, by market)

| market   |   count |        mean |         std |        min |             10% |              25% |         50% |         75% |         90% |         max |
|:---------|--------:|------------:|------------:|-----------:|----------------:|-----------------:|------------:|------------:|------------:|------------:|
| CAD      |     394 | 7.58795e+06 | 1.64883e+07 | -139.986   | 65088.3         | 276309           | 1.67643e+06 | 6.50039e+06 | 2.19712e+07 | 1.47974e+08 |
| USD      |     674 | 1.87666e+08 | 7.48885e+08 |    2.79918 |     8.38191e+06 |      2.17657e+07 | 5.67044e+07 | 1.39352e+08 | 3.32344e+08 | 1.51871e+10 |

## Data freshness note

All series end **2026-11-06** (~2 weeks stale relative to today, 2026-11-21). Confirm upstream download cadence before Phase 2 modeling.

Visual: `reports/viz/phase_0_data_audit.html`
