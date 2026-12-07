# Survivorship and adjustment check (pre-screen gate, WI-12 blocker)

Date: 2026-11-24. Universe: `data/processed/market=*/symbol=*.parquet`, symbols with >= 250 ok bars (1,174 symbols).

## Results

| Check | Result | Reading |
|---|---|---|
| Last bar date across symbols | All 1,174 end in 2026. 0 symbols end before 2025. | No delisted or acquired names in the universe. **Survivorship bias is present.** |
| Split-sized jumps, sample AAPL (2014 7:1, 2020 4:1) | No |ret| > 40% events. | AAPL series is split-adjusted. Adjustment is not verified across the universe. |
| |daily return| > 40% events | 1,217 events in 250 symbols. | Mix of real crashes (2008, 2016, 2020) and unadjusted splits or data errors. |
| |daily return| > 50% | 637 events in 163 symbols; 137 are drops of more than 50%. | Needs a split/data-error decision before labels are used in the screen. |
| Daily return > +100% | 93 events in 40 symbols (e.g. SCR 2023-10-05 +1,444%, RIO 2016-06-30 +700%). | Most look like unadjusted corporate actions or bad prints. |
| Min close < 0.05 | 7 symbols. | Penny-price tails; ATR-normalised MFE inflated (the plan's `mfe_atr > 100` flag, 1 part). |

## Consequence for the screen

- MFE and MAE tails are biased upward: the names that failed are absent, and the largest jumps are at least partly unadjusted.
- Target C frontier rates (for example 71.7% at U>=3, H=90) are likely overstated versus a survivors-plus-delisted universe. The size of the bias is not measured.

## Options (decision needed before WI-12)

1. Accept survivors-only with a caveat in `reports/02_features_splits.md`. Cheapest. Screen results read as upper bounds.
2. Source delisted history before the screen. Not available in `~/projects/signals/data/raw_ohlcv` (same 1,174 symbols). Requires a new data pull.
3. Quarantine data-error events: exclude bars with |ret| > 50% from labels and features, or mark them and re-run the screen with and without. Does not fix survivorship, only the adjustment and data-error tails.

Recommended: option 3 now (cheap, reversible, removes the worst prints) plus option 1 in the report. Option 2 only if the screen's top survivors depend on the upper tail.

*Basis: `pyarrow` scans of processed parts; no external reference data was checked, so the adjustment finding is a sample (AAPL) plus jump statistics, not a full audit.*
