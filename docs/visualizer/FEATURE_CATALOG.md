# FEATURE CATALOG — L0 feature source of truth (WI-102 / D-030 Section B)

This document is the **single source of truth** for the feature catalog. The offline
job `tools/visualizer/build_catalog_tables.py` PARSES the table below to build
`state/viz/catalog/catalog.json` and to select panel columns for the association
parquet. Code and this doc therefore cannot drift: a feature missing here stops the
job, and a row here that is absent from the panel fails the consistency test.

**Editing contract:** keep the six columns exactly `name | intention | formula |
window | source | how_to_read`. One feature per row, no `|` inside a cell, no blank
rows. Intention tag must be one of: entry-setup, stop-risk, exit-timing,
volatility-state, cross-sectional context. All 89 float32 panel features are listed.

Intention tags: **entry-setup** = initiate a position; **stop-risk** = size / stop
width; **exit-timing** = trim or close; **volatility-state** = regime context;
**cross-sectional context** = compare across symbols.

## Features

| name | intention | formula | window | source | how_to_read |
|---|---|---|---|---|---|
| rsi_5 | entry-setup | RSI(5) = 100·avg_gain/(avg_gain + avg_loss) over 5 bars | 5 | src/feature_engine.py | Below 30 = washed-out sellers (mean-reversion long setup); above 70 = stretched. Pair with ADX — low ADX means RSI extremes chop. |
| rsi_14 | entry-setup | RSI(14) = 100·avg_gain/(avg_gain + avg_loss) over 14 bars | 14 | src/feature_engine.py | Below 30 = washed-out sellers (mean-reversion long setup); above 70 = stretched. Pair with ADX — low ADX means RSI extremes chop. |
| rsi_21 | entry-setup | RSI(21) = 100·avg_gain/(avg_gain + avg_loss) over 21 bars | 21 | src/feature_engine.py | Below 30 = washed-out sellers (mean-reversion long setup); above 70 = stretched. Pair with ADX — low ADX means RSI extremes chop. |
| rsi_14_slope_5 | exit-timing | 5-bar slope of RSI(14): (RSI_t − RSI_t-5)/5 | 14/5 | src/feature_engine.py | Positive slope = momentum re-igniting after an RSI reset; falling toward 50 = fading trend, watch for failed breakouts. |
| bb_pct_b_5 | entry-setup | (close − SMA5)/(2·2·sigma5); 0 = lower band, 1 = upper band | 5 | src/feature_engine.py | Below 0 = outside lower band (mean-reversion long candidate); above 1 = crowded upper band. In strong trends %B can ride the band. |
| bb_width_5 | volatility-state | (upper − lower)/SMA5 = 4·sigma5/SMA5 | 5 | src/feature_engine.py | Low width = squeeze (breakout risk building); high = expanded volatility. Read as regime, not direction. |
| bb_pct_b_10 | entry-setup | (close − SMA10)/(2·2·sigma10); 0 = lower band, 1 = upper band | 10 | src/feature_engine.py | Below 0 = outside lower band (mean-reversion long candidate); above 1 = crowded upper band. In strong trends %B can ride the band. |
| bb_width_10 | volatility-state | (upper − lower)/SMA10 = 4·sigma10/SMA10 | 10 | src/feature_engine.py | Low width = squeeze (breakout risk building); high = expanded volatility. Read as regime, not direction. |
| bb_pct_b_20 | entry-setup | (close − SMA20)/(2·2·sigma20); 0 = lower band, 1 = upper band | 20 | src/feature_engine.py | Below 0 = outside lower band (mean-reversion long candidate); above 1 = crowded upper band. In strong trends %B can ride the band. |
| bb_width_20 | volatility-state | (upper − lower)/SMA20 = 4·sigma20/SMA20 | 20 | src/feature_engine.py | Low width = squeeze (breakout risk building); high = expanded volatility. Read as regime, not direction. |
| bb_pct_b_50 | entry-setup | (close − SMA50)/(2·2·sigma50); 0 = lower band, 1 = upper band | 50 | src/feature_engine.py | Below 0 = outside lower band (mean-reversion long candidate); above 1 = crowded upper band. In strong trends %B can ride the band. |
| bb_width_50 | volatility-state | (upper − lower)/SMA50 = 4·sigma50/SMA50 | 50 | src/feature_engine.py | Low width = squeeze (breakout risk building); high = expanded volatility. Read as regime, not direction. |
| bb_pct_b_100 | entry-setup | (close − SMA100)/(2·2·sigma100); 0 = lower band, 1 = upper band | 100 | src/feature_engine.py | Below 0 = outside lower band (mean-reversion long candidate); above 1 = crowded upper band. In strong trends %B can ride the band. |
| bb_width_100 | volatility-state | (upper − lower)/SMA100 = 4·sigma100/SMA100 | 100 | src/feature_engine.py | Low width = squeeze (breakout risk building); high = expanded volatility. Read as regime, not direction. |
| macd_norm_line | entry-setup | (EMA12 − EMA26)/close | 12/26/9 | src/feature_engine.py | Zero-crossing = trend switch; height = momentum. Confirm with ADX so flat markets do not fake signals. |
| macd_norm_hist | entry-setup | (MACD − signal9)/close | 12/26/9 | src/feature_engine.py | Histogram turning back toward zero = momentum decay, often an exit/trim cue; extreme prints = stretched trend. |
| adx_5 | entry-setup | Wilder ADX(5) = smoothed directional movement index | 5 | src/feature_engine.py | Above 25 = trending (trust directional signals); below 20 = chop (prefer mean-reversion tools). |
| di_spread_5 | entry-setup | (+DI5 − −DI5) over 5 bars | 5 | src/feature_engine.py | Sign = directional bias, magnitude = conviction. Require ADX above threshold to avoid low-conviction whipsaw. |
| adx_10 | entry-setup | Wilder ADX(10) = smoothed directional movement index | 10 | src/feature_engine.py | Above 25 = trending (trust directional signals); below 20 = chop (prefer mean-reversion tools). |
| di_spread_10 | entry-setup | (+DI10 − −DI10) over 10 bars | 10 | src/feature_engine.py | Sign = directional bias, magnitude = conviction. Require ADX above threshold to avoid low-conviction whipsaw. |
| adx_20 | entry-setup | Wilder ADX(20) = smoothed directional movement index | 20 | src/feature_engine.py | Above 25 = trending (trust directional signals); below 20 = chop (prefer mean-reversion tools). |
| di_spread_20 | entry-setup | (+DI20 − −DI20) over 20 bars | 20 | src/feature_engine.py | Sign = directional bias, magnitude = conviction. Require ADX above threshold to avoid low-conviction whipsaw. |
| adx_50 | entry-setup | Wilder ADX(50) = smoothed directional movement index | 50 | src/feature_engine.py | Above 25 = trending (trust directional signals); below 20 = chop (prefer mean-reversion tools). |
| di_spread_50 | entry-setup | (+DI50 − −DI50) over 50 bars | 50 | src/feature_engine.py | Sign = directional bias, magnitude = conviction. Require ADX above threshold to avoid low-conviction whipsaw. |
| adx_100 | entry-setup | Wilder ADX(100) = smoothed directional movement index | 100 | src/feature_engine.py | Above 25 = trending (trust directional signals); below 20 = chop (prefer mean-reversion tools). |
| di_spread_100 | entry-setup | (+DI100 − −DI100) over 100 bars | 100 | src/feature_engine.py | Sign = directional bias, magnitude = conviction. Require ADX above threshold to avoid low-conviction whipsaw. |
| atr_pct_5 | stop-risk | ATR(5)/close · 100 | 5 | src/feature_engine.py | Sets stop width in percent; rising ATR means wider stops / smaller size. Not directional on its own. |
| atr_pct_10 | stop-risk | ATR(10)/close · 100 | 10 | src/feature_engine.py | Sets stop width in percent; rising ATR means wider stops / smaller size. Not directional on its own. |
| atr_pct_20 | stop-risk | ATR(20)/close · 100 | 20 | src/feature_engine.py | Sets stop width in percent; rising ATR means wider stops / smaller size. Not directional on its own. |
| atr_pct_50 | stop-risk | ATR(50)/close · 100 | 50 | src/feature_engine.py | Sets stop width in percent; rising ATR means wider stops / smaller size. Not directional on its own. |
| atr_pct_100 | stop-risk | ATR(100)/close · 100 | 100 | src/feature_engine.py | Sets stop width in percent; rising ATR means wider stops / smaller size. Not directional on its own. |
| obv_zscore_5 | exit-timing | z-score of 5-bar change in on-balance volume | 5 | src/feature_engine.py | Rising z = accumulation confirming price; divergence versus price = distribution, a trim/exit cue. |
| obv_zscore_10 | exit-timing | z-score of 10-bar change in on-balance volume | 10 | src/feature_engine.py | Rising z = accumulation confirming price; divergence versus price = distribution, a trim/exit cue. |
| obv_zscore_20 | exit-timing | z-score of 20-bar change in on-balance volume | 20 | src/feature_engine.py | Rising z = accumulation confirming price; divergence versus price = distribution, a trim/exit cue. |
| obv_zscore_50 | exit-timing | z-score of 50-bar change in on-balance volume | 50 | src/feature_engine.py | Rising z = accumulation confirming price; divergence versus price = distribution, a trim/exit cue. |
| obv_zscore_100 | exit-timing | z-score of 100-bar change in on-balance volume | 100 | src/feature_engine.py | Rising z = accumulation confirming price; divergence versus price = distribution, a trim/exit cue. |
| hurst_20 | volatility-state | R/S Hurst exponent estimated on 20-bar log returns | 20 | src/feature_engine.py | H above 0.5 = persistent (trend-following regime); below 0.5 = anti-persistent (mean-reverting); near 0.5 = random walk. |
| hurst_50 | volatility-state | R/S Hurst exponent estimated on 50-bar log returns | 50 | src/feature_engine.py | H above 0.5 = persistent (trend-following regime); below 0.5 = anti-persistent (mean-reverting); near 0.5 = random walk. |
| hurst_100 | volatility-state | R/S Hurst exponent estimated on 100-bar log returns | 100 | src/feature_engine.py | H above 0.5 = persistent (trend-following regime); below 0.5 = anti-persistent (mean-reverting); near 0.5 = random walk. |
| frac_diff_close | volatility-state | Fractionally differenced close (d approximately 0.4), memory-preserving | n/a | src/feature_engine.py | Stationary-ish price transform; its sign is trend state. Use in plots instead of raw price to avoid spurious levels. |
| entropy_10 | volatility-state | Shannon entropy of return-sign bins over 10 bars | 10 | src/feature_engine.py | High entropy = disordered/choppy returns; low = structured. A regime filter, not a direction. |
| entropy_20 | volatility-state | Shannon entropy of return-sign bins over 20 bars | 20 | src/feature_engine.py | High entropy = disordered/choppy returns; low = structured. A regime filter, not a direction. |
| kalman_spread_atr | stop-risk | (price − Kalman fair value)/ATR | kalman/atr | src/feature_engine.py | Large absolute spread = price far from fair value in ATR units — mean-reversion stretch and stop risk. |
| kama_er_5 | entry-setup | KAMA efficiency ratio = abs(P_t − P_t-5) / sum(abs(dP)) over 5 | 5 | src/feature_engine.py | Near 1 = clean trend (KAMA fast); near 0 = choppy (KAMA slow). A directionality-quality filter. |
| kama_er_10 | entry-setup | KAMA efficiency ratio = abs(P_t − P_t-10) / sum(abs(dP)) over 10 | 10 | src/feature_engine.py | Near 1 = clean trend (KAMA fast); near 0 = choppy (KAMA slow). A directionality-quality filter. |
| kama_er_20 | entry-setup | KAMA efficiency ratio = abs(P_t − P_t-20) / sum(abs(dP)) over 20 | 20 | src/feature_engine.py | Near 1 = clean trend (KAMA fast); near 0 = choppy (KAMA slow). A directionality-quality filter. |
| kama_er_50 | entry-setup | KAMA efficiency ratio = abs(P_t − P_t-50) / sum(abs(dP)) over 50 | 50 | src/feature_engine.py | Near 1 = clean trend (KAMA fast); near 0 = choppy (KAMA slow). A directionality-quality filter. |
| kama_er_100 | entry-setup | KAMA efficiency ratio = abs(P_t − P_t-100) / sum(abs(dP)) over 100 | 100 | src/feature_engine.py | Near 1 = clean trend (KAMA fast); near 0 = choppy (KAMA slow). A directionality-quality filter. |
| vwap_zscore_5 | exit-timing | (close − rolling VWAP5)/sigma5 | 5 | src/feature_engine.py | Above 0 = trading above VWAP (strength); extreme z = stretched, fade for exit timing. |
| vwap_zscore_10 | exit-timing | (close − rolling VWAP10)/sigma10 | 10 | src/feature_engine.py | Above 0 = trading above VWAP (strength); extreme z = stretched, fade for exit timing. |
| vwap_zscore_20 | exit-timing | (close − rolling VWAP20)/sigma20 | 20 | src/feature_engine.py | Above 0 = trading above VWAP (strength); extreme z = stretched, fade for exit timing. |
| vwap_zscore_50 | exit-timing | (close − rolling VWAP50)/sigma50 | 50 | src/feature_engine.py | Above 0 = trading above VWAP (strength); extreme z = stretched, fade for exit timing. |
| vwap_zscore_100 | exit-timing | (close − rolling VWAP100)/sigma100 | 100 | src/feature_engine.py | Above 0 = trading above VWAP (strength); extreme z = stretched, fade for exit timing. |
| amihud_5 | cross-sectional context | mean(abs(ret)/dollar volume) over 5 bars | 5 | src/feature_engine.py | High Amihud = illiquid / high price impact — wider slippage, avoid size. Compare across symbols. |
| amihud_10 | cross-sectional context | mean(abs(ret)/dollar volume) over 10 bars | 10 | src/feature_engine.py | High Amihud = illiquid / high price impact — wider slippage, avoid size. Compare across symbols. |
| amihud_20 | cross-sectional context | mean(abs(ret)/dollar volume) over 20 bars | 20 | src/feature_engine.py | High Amihud = illiquid / high price impact — wider slippage, avoid size. Compare across symbols. |
| amihud_50 | cross-sectional context | mean(abs(ret)/dollar volume) over 50 bars | 50 | src/feature_engine.py | High Amihud = illiquid / high price impact — wider slippage, avoid size. Compare across symbols. |
| amihud_100 | cross-sectional context | mean(abs(ret)/dollar volume) over 100 bars | 100 | src/feature_engine.py | High Amihud = illiquid / high price impact — wider slippage, avoid size. Compare across symbols. |
| yangzhang_5 | volatility-state | Yang-Zhang range-based volatility over 5 bars (annualized) | 5 | src/feature_engine.py | Robust vol using overnight plus intraday ranges; rising = risk expansion. Feeds regime and sizing. |
| yangzhang_10 | volatility-state | Yang-Zhang range-based volatility over 10 bars (annualized) | 10 | src/feature_engine.py | Robust vol using overnight plus intraday ranges; rising = risk expansion. Feeds regime and sizing. |
| yangzhang_20 | volatility-state | Yang-Zhang range-based volatility over 20 bars (annualized) | 20 | src/feature_engine.py | Robust vol using overnight plus intraday ranges; rising = risk expansion. Feeds regime and sizing. |
| yangzhang_50 | volatility-state | Yang-Zhang range-based volatility over 50 bars (annualized) | 50 | src/feature_engine.py | Robust vol using overnight plus intraday ranges; rising = risk expansion. Feeds regime and sizing. |
| yangzhang_100 | volatility-state | Yang-Zhang range-based volatility over 100 bars (annualized) | 100 | src/feature_engine.py | Robust vol using overnight plus intraday ranges; rising = risk expansion. Feeds regime and sizing. |
| range_pos_f3 | exit-timing | (close − low3)/(high3 − low3) | 3 | src/feature_engine.py | Near 1 = at the N-bar high (breakout strength); 1 with fading momentum = exit cue. Near 0 = at the low. |
| range_width_f3 | volatility-state | (high3 − low3)/close | 3 | src/feature_engine.py | Normalized trading range; wide = volatile regime, narrow = compression. Scale stops and size with it. |
| range_pos_f6 | exit-timing | (close − low6)/(high6 − low6) | 6 | src/feature_engine.py | Near 1 = at the N-bar high (breakout strength); 1 with fading momentum = exit cue. Near 0 = at the low. |
| range_width_f6 | volatility-state | (high6 − low6)/close | 6 | src/feature_engine.py | Normalized trading range; wide = volatile regime, narrow = compression. Scale stops and size with it. |
| donchian_break_f6 | entry-setup | 1 if close >= max(high over 6 bars) else 0 | 6 | src/feature_engine.py | Binary breakout flag: 1 = new N-bar high (trend entry trigger). Zeros dominate, so read AUC carefully. |
| range_pos_f9 | exit-timing | (close − low9)/(high9 − low9) | 9 | src/feature_engine.py | Near 1 = at the N-bar high (breakout strength); 1 with fading momentum = exit cue. Near 0 = at the low. |
| range_width_f9 | volatility-state | (high9 − low9)/close | 9 | src/feature_engine.py | Normalized trading range; wide = volatile regime, narrow = compression. Scale stops and size with it. |
| range_pos_f15 | exit-timing | (close − low15)/(high15 − low15) | 15 | src/feature_engine.py | Near 1 = at the N-bar high (breakout strength); 1 with fading momentum = exit cue. Near 0 = at the low. |
| range_width_f15 | volatility-state | (high15 − low15)/close | 15 | src/feature_engine.py | Normalized trading range; wide = volatile regime, narrow = compression. Scale stops and size with it. |
| donchian_break_f15 | entry-setup | 1 if close >= max(high over 15 bars) else 0 | 15 | src/feature_engine.py | Binary breakout flag: 1 = new N-bar high (trend entry trigger). Zeros dominate, so read AUC carefully. |
| range_pos_f24 | exit-timing | (close − low24)/(high24 − low24) | 24 | src/feature_engine.py | Near 1 = at the N-bar high (breakout strength); 1 with fading momentum = exit cue. Near 0 = at the low. |
| range_width_f24 | volatility-state | (high24 − low24)/close | 24 | src/feature_engine.py | Normalized trading range; wide = volatile regime, narrow = compression. Scale stops and size with it. |
| range_pos_f39 | exit-timing | (close − low39)/(high39 − low39) | 39 | src/feature_engine.py | Near 1 = at the N-bar high (breakout strength); 1 with fading momentum = exit cue. Near 0 = at the low. |
| range_width_f39 | volatility-state | (high39 − low39)/close | 39 | src/feature_engine.py | Normalized trading range; wide = volatile regime, narrow = compression. Scale stops and size with it. |
| range_pos_f63 | exit-timing | (close − low63)/(high63 − low63) | 63 | src/feature_engine.py | Near 1 = at the N-bar high (breakout strength); 1 with fading momentum = exit cue. Near 0 = at the low. |
| range_width_f63 | volatility-state | (high63 − low63)/close | 63 | src/feature_engine.py | Normalized trading range; wide = volatile regime, narrow = compression. Scale stops and size with it. |
| range_pos_f102 | exit-timing | (close − low102)/(high102 − low102) | 102 | src/feature_engine.py | Near 1 = at the N-bar high (breakout strength); 1 with fading momentum = exit cue. Near 0 = at the low. |
| range_width_f102 | volatility-state | (high102 − low102)/close | 102 | src/feature_engine.py | Normalized trading range; wide = volatile regime, narrow = compression. Scale stops and size with it. |
| range_compression_f6_39 | volatility-state | range_width_f6 / range_width_f39 (short over long) | 6/39 | src/feature_engine.py | Below 1 = short range inside long range (coiling) — breakout watch; above 1 = expansion. |
| range_compression_f15_102 | volatility-state | range_width_f15 / range_width_f102 (short over long) | 15/102 | src/feature_engine.py | Below 1 = short range inside long range (coiling) — breakout watch; above 1 = expansion. |
| pct_from_high_f102 | exit-timing | close/max(high over 102) − 1 | 102 | src/feature_engine.py | Zero = at the N-bar high; deeply negative = extended drawdown. Combine with range_pos to time exits. |
| pct_from_low_f102 | exit-timing | close/min(low over 102) − 1 | 102 | src/feature_engine.py | Zero = at the N-bar low; small positive = sitting on support. Rising off zero = recovery from the bottom. |
| fib_dist_f15 | entry-setup | distance to nearest fib retracement (38.2/50/61.8%) of the 15-bar swing | 15 | src/feature_engine.py | Near zero = price at a fib level — potential reaction / entry zone. Sign tells which side of the level. |
| fib_dist_f39 | entry-setup | distance to nearest fib retracement (38.2/50/61.8%) of the 39-bar swing | 39 | src/feature_engine.py | Near zero = price at a fib level — potential reaction / entry zone. Sign tells which side of the level. |
| fib_dist_f102 | entry-setup | distance to nearest fib retracement (38.2/50/61.8%) of the 102-bar swing | 102 | src/feature_engine.py | Near zero = price at a fib level — potential reaction / entry zone. Sign tells which side of the level. |
| gap_z | cross-sectional context | (open − previous close)/sigma of recent overnight gaps | gaps | src/feature_engine.py | Large positive = gap-up news move; extreme gaps often mean-revert. Compare gap magnitude across the universe. |

## Targets (association columns in `assoc.parquet`)

Binary first-touch / holding targets from `data/features/targets_*.parquet` (L1):

- `y_15d_high` / `y_15d_low` — first touch of the +/− 15-day barrier.
- `y_20d_up` / `y_20d_down` / `y_20d_stay` — 20-day up / down / hold outcome.

Association columns per (feature, target, market): `rank_ic` (Spearman) and `auc`
(Mann-Whitney AUC proxy of the raw feature score vs the binary target), averaged
out-of-fold where a `fold_*` assignment is available, plus `n_rows` / `n_folds`.

## Parsing contract (for maintainers)

`build_catalog_tables.parse_catalog_doc()` reads every line beginning with `|`,
uses the first as the header, skips the `---` separator, and returns one dict per
feature row. Do not add other pipe-tables above the Features table.
