# OHLCVchecker

A CLI and Python library that audits OHLCV market datasets for integrity errors before backtesting or analysis.

- Validate candle logic: flag rows where high < max(open, close), low > min(open, close), or volume is negative/zero.
- Detect timestamp gaps, duplicates, and misaligned intervals across timeframes (1m, 1h, 1d) against expected market calendars.
- Spot outliers via rolling statistics: abnormal body/wick sizes, volume spikes, and flat-line sequences indicating stale feeds.
- Ingest CSV, Parquet, and exchange APIs with a pluggable loader interface.
- Output a summary report (terminal + HTML) with error counts, affected time ranges, and an optional cleaned-dataset export.
