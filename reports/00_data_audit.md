# Phase 0 — Data Audit

Raw: 1,068 symbols (674 USD, 394 CAD), daily bars 2006-10-26 → 2026-11-06. Processed copy at `data/processed/` (zstd parquet, float32). Per-symbol metrics: `reports/phase0_audit_summary.csv`.

## Key numbers

- Usable history (≥250 bars): **1,060/1,068** (8 dropped: short histories).

- Median rows/symbol: USD 5,025 (~20y), CAD 4,551 (~18y).

- Anomalies: zero/neg volume rows 22596, bad OHLC (high<low) 2341, |ret|>50% events 713, calendar gaps >4d 7526.

## 10 least-liquid tickers (candidate exclusions — Gate 1 decision)

| market   | ticker   |   n_rows |   med_dollar_vol |   zero_vol |   big_gap |
|:---------|:---------|---------:|-----------------:|-----------:|----------:|
| CAD      | HMMC     |     3672 |       -131.279   |        891 |        18 |
| USD      | BMNR     |     3479 |          2.79918 |       1609 |       106 |
| CAD      | ECOR     |     3434 |        368.291   |       1492 |         6 |
| USD      | AUGO     |     3841 |        496.2     |       1651 |         4 |
| CAD      | SBI      |     3543 |        624       |       1328 |         6 |
| CAD      | HSLV     |     1582 |       3843.75    |        493 |         5 |
| CAD      | SDE      |     4772 |       6970.84    |        486 |        38 |
| CAD      | MNO      |     3796 |       7882.17    |        505 |         5 |
| CAD      | ELE      |     4076 |       8414.1     |        848 |        39 |
| CAD      | AFM      |     3934 |       9784.25    |        591 |        22 |

## Liquidity quantiles (median daily dollar volume, by market)

| market   |   count |        mean |         std |        min |             10% |              25% |         50% |         75% |         90% |         max |
|:---------|--------:|------------:|------------:|-----------:|----------------:|-----------------:|------------:|------------:|------------:|------------:|
| CAD      |     417 | 7.59276e+06 | 1.64159e+07 | -131.279   | 65743.6         | 276017           | 1.72624e+06 | 6.54766e+06 | 2.21507e+07 | 1.48743e+08 |
| USD      |     767 | 1.76608e+08 | 7.18664e+08 |    2.79918 |     8.55047e+06 |      2.17846e+07 | 5.53512e+07 | 1.35651e+08 | 3.03495e+08 | 1.52007e+10 |

## Data freshness note

All series end **2026-11-06** (~2 weeks stale relative to today, 2026-11-21). Confirm upstream download cadence before Phase 2 modeling.

Visual: `reports/viz/phase_0_data_audit.html`
