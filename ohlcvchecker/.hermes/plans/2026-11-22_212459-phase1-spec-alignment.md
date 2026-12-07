# Phase 1 spec alignment — overwrite Phase 1 outputs to match the attached spec

Status: PLAN ONLY. Nothing executed. Gate 1 is reopened by decision (2026-11-22).

## Goal

Rebuild Phase 1 (target EDA) so every metric in the attached spec is computed from OHLCV, the excursion store and the dashboards match the spec, the old outputs are archived, and the Gate 1 decision log is updated for human re-approval.

## Decisions already made (from user)

| Question | Decision |
|---|---|
| Scope | Full rebuild: docs, viz, and recompute `excursions_ext.parquet` and `data/processed/viz_prep/` with the new metrics. |
| Old outputs | Preserve under `reports/archive/2026-11-22/` and `data/processed/archive/2026-11-22/` before overwriting. |
| Velocity | Spec definition `vel_atr = MFE_ATR / max(Bars_to_Peak, 1)` is primary. Old net-per-bar stays as `vel_atr_net` (secondary). |
| Gate | Gate 1 reopened. Update the decision log in `docs/DESIGN.md`. Phase 2 waits for re-approval. |

## Current context (verified read-only on 2026-11-22)

- Repo: `~/projects/signals/ohlcvchecker`, branch `main`, HEAD `97a9c9c`. Only untracked file: `opencode.json` (do not touch).
- No `pyproject.toml`, no `tests/`, no `pytest` in `.venv`. Python is `.venv/bin/python` (uv-managed).
- Raw bars: `~/projects/signals/data/raw_ohlcv/market={CAD,USD}/symbol=*.parquet` (read-only). Columns: `date, open, high, low, close, volume, average, barCount`. 1,184 symbols (417 CAD, 767 USD). AAPL and RY end 2026-11-20.
- Processed store `data/processed/market=*/symbol=*.parquet` adds `dollar_volume`, `ok`. `data/processed/` is gitignored. AAPL: all 5,048 rows have `ok=True`, none with `volume<=0`.
- `data/processed/excursions_ext.parquet`: 43,608,192 rows, 20 columns, built by `src/phase1_target_eda_ext.py` in 130 s single process (`logs/phase1_ext.log`).
- **Bug found in the current store.** `path_eff` divides a fractional return by a price-unit path length (`src/phase1_target_eda_ext.py`, the `eff = np.abs(ret) / np.maximum(path_len, 1e-9)` line). The Kaufman ER needs price units on both sides. The old medians (0.014 at H=3, 0.002 at H=250) are dimensionally wrong. The test in Step D4 demonstrates this. Every value in `reports/01_target_eda.md` section 4 that uses path efficiency must be regenerated.
- **Leakage note.** The regime cut points (`vol_reg` terciles) use full-sample quantiles of `vol20`. The docstring claims "past data only", which is inaccurate for the thresholds. Decision in this plan: keep them as EDA-only labels and say so in the docs (see Risks).
- `src/phase2_features_labels.py` does NOT read `excursions_ext.parquet`. Phase 2 artifacts are not rebuilt in this plan.
- `config/settings.yaml` `target_eda.horizons_bars` still says `[3,5,10,15,20]` (the old Gate-1 run). The ext script hardcodes Fibonacci horizons. Step H3 fixes the config.
- Old outputs preserved in git at `7492c9e` (original Gate-1 run). The current ext outputs are only in the working tree.

**Read-before-edit warning.** Steps E, F and G touch `src/phase1_summary_ext.py` (121 lines), `src/phase1_viz_prep_ext.py` (523 lines), `src/phase1_viz_build_ext.py` (645 lines) and `src/phase1_viz_candles.py` (120 lines). They were not read in full while writing this plan. The implementer must read each file completely before editing it. Steps E–G fix the output contract (file names, columns, dropdown values) so the reading does not change the target.

## Architecture / proposed approach

Move every per-bar metric into one pure-numpy kernel module, `src/phase1_metrics.py`, with tests written first. The compute script `src/phase1_target_eda_ext.py` calls the kernel per symbol and streams a new store (written to a temp file, then atomically renamed). The prep layer and dashboards read only the store, as they do now. The `ok` filter, the per-symbol streaming, and the ATR14 Wilder definition stay the same, so the row count stays 43,608,192.

## Metric inventory (target store columns)

Store keys: `market, ticker, date, H, wd`.

| Group | Columns (type) | Definition (entry t, window t+1..t+H, all ATR14 Wilder) |
|---|---|---|
| Excursion | `mfe_pct, mae_pct, ret_pct` (f32) | `max(High)/Close[t]-1`, `min(Low)/Close[t]-1`, `Close[t+H]/Close[t]-1` |
| Excursion ATR | `mfe_atr, mae_atr` (f32) | `(max High - Close[t])/ATR`, `(min Low - Close[t])/ATR` (negative sign, as the old EDA) |
| Duration | `dur_peak, dur_bottom` (i16) | first bar index 1..H of max High / min Low |
| Velocity (spec) | `vel_pct, vel_atr` (f32) | `mfe_pct / max(dur_peak,1)`, `mfe_atr / max(dur_peak,1)` |
| Velocity (old) | `vel_pct_net, vel_atr_net` (f32) | `ret_pct/H`, `(Close[t+H]-Close[t])/ATR/H` |
| Path | `dd_before_peak_atr` (f32) | max over bars <= peak of (running max High - Low), /ATR (old definition, kept) |
| Path | `mae_before_peak_atr` (f32) | `(min Low over t+1..t+dur_peak - Close[t])/ATR`, entry-based, <= 0 |
| Path | `mfe_before_bottom_atr` (f32) | `(max High over t+1..t+dur_bottom - Close[t])/ATR`, inclusive of bottom bar |
| Path | `path_eff` (f32) | `abs(Close[t+H]-Close[t]) / sum(abs(diff Close t..t+H))` (price units, FIXED) |
| Payoff | `payoff_ratio` (f32) | `mfe_atr / max(abs(mae_before_peak_atr), 0.05)` |
| Giveback | `close_giveback` (f32) | `(Peak_H - Close[t+H]) / (Peak_H - Close[t])`, NaN if `(Peak_H-Close[t])/ATR < 0.1` |
| Barrier | `ft_1atr, ft_1p5atr, ft_2atr` (i16) | first bar k (1..H) with High >= Close[t] + m*ATR; 0 = not touched in H |
| Intraday | `oc_H` (f32) | `Close[t+H]/Open[t+1] - 1` (drift excluding the overnight gap at entry) |
| Gap | `gap_share` (f32) | `sum_{i=t+1..t+H} abs(Open[i]-Close[i-1]) / sum(High-Low)` over the window |
| Bar mix | `up_down_ratio` (f32) | `count(Close>Open) / max(count(Close<Open),1)` over window |
| Volume | `fwd_rvol_peak` (f32) | `Volume[t+dur_peak] / SMA20(Volume)[t]` |
| Forward vol | `fwd_rv` (f32) | `sqrt(mean(r^2))`, `r = ln(Close_i/Close_{i-1})`, i in t+1..t+H |
| Forward vol | `vol_ratio_fwd` (f32) | `fwd_rv / yz_H` |
| Trailing vol | `yz_H` (f32) | Yang-Zhang over the H bars t-H+1..t (all known at t) |
| Trailing vol | `natr14, pk20, gk20, rs20, yz20` (f32) | ATR/Close; Parkinson, Garman-Klass, Rogers-Satchell, Yang-Zhang over 20 bars ending at t |
| Liquidity | `rvol20, dv_med63, amihud20` (f32) | `Volume/SMA20(Volume)`; rolling-63 median of `Close*Volume` (min 21); rolling-20 mean of `abs(ret1)/(Close*Volume)` |
| Pivots R=3 | `piv_{hi,lo}_win, piv_{hi,lo}_conf_win` (i16) | count of pivots located / confirmed (location+R) in t+1..t+H |
| Pivots R=5 | `piv5_{hi,lo}_win, piv5_{hi,lo}_conf_win` (i16) | same with R=5 (L=R=5, spec) |
| Regime | `vol_reg` (i8), `trd_reg` (i8), `wd` (i8) | vol tercile (-1 warm-up), trend vs SMA100 (+2%/-2% band), weekday of t (0=Mon) |

Old names removed: `vel_atr_bar` → `vel_atr_net`, `vel_pct_bar` → `vel_pct_net`. The spec `vel_atr` and `vel_pct` replace nothing; they are new columns.

Derived in prep, not stored: `log_mfe = ln(1+mfe_pct)`, `log_mae = ln(1+mae_pct)`, `log_ret = ln(1+ret_pct)`, `boundary = (dur_peak == H)`, `dur_bottom`-boundary likewise, MWF/Tue-Thu groups from `wd`.

---

## Step 0 — Preconditions (read-only)

**0.1** Confirm clean state.
```bash
cd ~/projects/signals/ohlcvchecker && git status --short && git log --oneline -1
```
Expected: `?? opencode.json` and `97a9c9c docs: Mac access via SSH tunnel + local reports server (port 8811)`. If any other change is listed, stop and ask.

**0.2** Confirm which files depend on the store.
```bash
cd ~/projects/signals/ohlcvchecker && grep -rln "excursions_ext\|vel_atr_bar\|vel_pct_bar" src/ tests/ 2>/dev/null
```
Expected (set to be migrated in Steps E–G): `src/phase1_summary_ext.py`, `src/phase1_viz_prep_ext.py`, `src/phase1_viz_build_ext.py`, `src/phase1_viz_candles.py`, `src/phase1_viz_ext.py`, `src/phase1_viz_slim.py`, `src/phase1_viz_verify_ext.py`. `src/phase2_features_labels.py` must NOT appear in the `excursions_ext` results. If it does, stop and ask.

**0.3** Check the zero-volume filter. Expected for AAPL: `rows 5048 ok 5048 ok&vol<=0 0`. Run this on three more symbols (CAD `RY`, USD `HMMC` is CAD — use `market=CAD/symbol=HMMC.parquet`, USD `BMNR`). If any `ok&vol<=0` count is nonzero, Step D1 keeps the explicit `volume > 0` filter in code. The row count then changes from 43,608,192 and the change must be recorded in the docs.

---

## Step A — Archive current Phase 1 outputs (reversible)

**A1** Create folders.
```bash
cd ~/projects/signals/ohlcvchecker && mkdir -p reports/archive/2026-11-22 data/processed/archive/2026-11-22
```
Expected: no output, exit 0.

**A2** Copy small artifacts (reports and viz).
```bash
cd ~/projects/signals/ohlcvchecker && cp -a reports/01_target_eda.md reports/phase1_*.csv reports/index.html reports/archive/2026-11-22/ && cp -a reports/viz/phase_1_*.html reports/archive/2026-11-22/
```

**A3** Move the big parquet and copy viz_prep (same filesystem, so `mv` is instant).
```bash
cd ~/projects/signals/ohlcvchecker && mv data/processed/excursions_ext.parquet data/processed/archive/2026-11-22/ && cp -a data/processed/viz_prep data/processed/archive/2026-11-22/
```

**A4** Write `reports/archive/2026-11-22/README.md` with exactly this content:
```markdown
# Archive — Phase 1 pre-spec-alignment outputs (2026-11-22)

Source commit: 97a9c9c (working-tree outputs as of 2026-11-22 02:47 UTC).
Reason: Phase 1 rebuilt to match the spec (new metrics, path_eff unit fix,
velocity definition, dashboard split). Original Gate-1 run: git 7492c9e.
Known defect in this archive: path_eff was dimensionally inconsistent (fraction / price).
```

**A5** Verify.
```bash
cd ~/projects/signals/ohlcvchecker && ls reports/archive/2026-11-22/ && du -sh data/processed/archive/2026-11-22/ && test ! -e data/processed/excursions_ext.parquet && echo MOVED_OK
```
Expected: the listing includes `01_target_eda.md`, `index.html`, `phase_1_candles_extrema.html`, `phase_1_target_eda.html`, the `phase1_*.csv` files and `README.md`; `du` reports about 2.2G; the last line is `MOVED_OK`.

---

## Step B — Test harness

**B1** Install pytest into the project venv.
```bash
cd ~/projects/signals/ohlcvchecker && uv pip install --python .venv/bin/python pytest && .venv/bin/python -m pytest --version
```
Expected: the last line starts with `pytest 8.` (or later major). Do not add pytest to any manifest; there is none.

**B2** Create `pytest.ini` at the repo root with exactly:
```ini
[pytest]
pythonpath = src
testpaths = tests
```

**B3** Create `tests/test_phase1_metrics.py` with exactly this content (the failing tests come first):
```python
import numpy as np
import pandas as pd
import pytest

from phase1_metrics import (
    atr14,
    fwd_window_metrics,
    pivot_flags,
    trailing_bar_metrics,
    yang_zhang,
)


def test_pivot_flags_picks_centre_extremes():
    arr = np.array([1, 2, 5, 3, 1, 2, 4, 2, 1], dtype=float)
    flags = pivot_flags(arr, True, 1)
    assert list(np.nonzero(flags)[0]) == [2, 6]


def test_pivot_flags_edges_never_pivot():
    arr = np.array([9, 1, 1, 1, 9], dtype=float)
    flags = pivot_flags(arr, False, 2)
    assert not flags[:2].any()
    assert not flags[-2:].any()


def test_atr14_constant_range():
    h = np.full(30, 11.0)
    l = np.full(30, 10.0)
    c = np.full(30, 10.5)
    assert np.allclose(atr14(h, l, c), 1.0)


def test_yang_zhang_constant_prices_zero_after_warmup():
    x = np.full(10, 10.0)
    yz = yang_zhang(x, x, x, x, 3)
    assert np.isnan(yz[:3]).all()
    assert np.allclose(yz[3:], 0.0)


# Hand-checked 4-bar fixture. Entry t=0, H=2, window bars 1..2.
O = np.array([10.0, 10.5, 11.5, 10.0])
HI = np.array([10.5, 12.0, 13.0, 10.5])
LO = np.array([9.5, 10.0, 11.0, 8.5])
CL = np.array([10.0, 11.0, 12.0, 9.0])
VOL = np.ones(4)
ATR = np.ones(4)
ONES = np.ones(4)


def _m():
    return fwd_window_metrics(O, HI, LO, CL, VOL, ATR, 2, ONES, ONES)


def test_fwd_window_hand_checked_t0():
    m = _m()
    assert m["mfe_atr"][0] == pytest.approx(3.0)
    assert m["mae_atr"][0] == pytest.approx(0.0)
    assert m["dur_peak"][0] == 2
    assert m["dur_bottom"][0] == 1
    assert m["ret_pct"][0] == pytest.approx(0.2)
    assert m["oc_H"][0] == pytest.approx(12 / 10.5 - 1)
    assert m["gap_share"][0] == pytest.approx(0.25)
    assert m["up_down_ratio"][0] == pytest.approx(2.0)
    assert m["mfe_before_bottom_atr"][0] == pytest.approx(2.0)
    assert m["mae_before_peak_atr"][0] == pytest.approx(0.0)
    assert m["payoff_ratio"][0] == pytest.approx(60.0)
    assert m["close_giveback"][0] == pytest.approx(1 / 3)
    assert m["ft_1atr"][0] == 1
    assert m["ft_1p5atr"][0] == 1
    assert m["ft_2atr"][0] == 1
    assert m["dd_before_peak_atr"][0] == pytest.approx(2.0)
    # Kaufman ER in price units: |12-10| / (|11-10| + |12-11|) = 1.0
    assert m["path_eff"][0] == pytest.approx(1.0)
    assert m["vel_atr"][0] == pytest.approx(1.5)
    assert m["vel_pct"][0] == pytest.approx(0.15)
    assert m["vel_atr_net"][0] == pytest.approx(1.0)
    assert m["vel_pct_net"][0] == pytest.approx(0.1)


def test_fwd_rv_uses_only_forward_returns():
    m = _m()
    expected = np.sqrt(np.mean([np.log(11 / 10) ** 2, np.log(12 / 11) ** 2]))
    assert m["fwd_rv"][0] == pytest.approx(expected)
    assert m["vol_ratio_fwd"][0] == pytest.approx(expected)  # yz_H denominator is 1


def test_trailing_bar_metrics_shapes_and_warmup():
    rng = np.random.default_rng(0)
    n = 120
    c = 50 + np.cumsum(rng.normal(0, 0.5, n))
    o = c + rng.normal(0, 0.1, n)
    h = np.maximum(o, c) + 0.3
    l = np.minimum(o, c) - 0.3
    v = rng.integers(100_000, 1_000_000, n).astype(float)
    m = trailing_bar_metrics(o, h, l, c, v)
    for k in ("natr14", "rvol20", "dv_med63", "amihud20", "pk20", "gk20", "rs20", "yz20", "sma_vol20"):
        assert len(m[k]) == n, k
    assert np.isnan(m["rvol20"][:19]).all()
    assert np.isfinite(m["natr14"][100:]).all()
```

**B4** Run — expected RED.
```bash
cd ~/projects/signals/ohlcvchecker && .venv/bin/python -m pytest tests/test_phase1_metrics.py -q 2>&1 | tail -3
```
Expected: collection error `ModuleNotFoundError: No module named 'phase1_metrics'`. Do not proceed unless this happens.

---

## Step C — Kernel module (GREEN)

**C1** Create `src/phase1_metrics.py` with exactly this content:
```python
"""Phase 1 spec-aligned metric kernels. Pure numpy/pandas, no I/O.

Conventions
- Inputs: 1-D arrays for ONE symbol, sorted by date, ok==True rows, any float dtype.
- Entry = bar t (known at close t). Forward window = bars t+1..t+H.
- Trailing metrics at t use bars <= t only.
- Extreme bars are inclusive: "before peak" segments include the peak bar.
"""
import numpy as np
import pandas as pd

GB_MIN_ATR = 0.1          # Close_Giveback undefined if (Peak-Close)/ATR below this
PAYOFF_FLOOR_ATR = 0.05   # floor on |MAE_before_Peak| in Payoff_Ratio
FT_MULTS = (1.0, 1.5, 2.0)


def atr14(h, l, c):
    """Wilder ATR(14), causal."""
    h = np.asarray(h, np.float64)
    l = np.asarray(l, np.float64)
    c = np.asarray(c, np.float64)
    prev = np.roll(c, 1)
    tr = np.maximum(h - l, np.maximum(np.abs(h - prev), np.abs(l - prev)))
    tr[0] = h[0] - l[0]
    a = tr.copy()
    for i in range(1, len(tr)):
        a[i] = (a[i - 1] * 13 + tr[i]) / 14
    return a


def pivot_flags(arr, is_high, R):
    """flags[i] is True iff arr[i] is the earliest extreme of its centred (2R+1) window.
    Confirmable at bar i+R. The first and last R bars are always False."""
    arr = np.asarray(arr, np.float64)
    n = len(arr)
    pad = np.full(n + 2 * R, -np.inf if is_high else np.inf)
    pad[R:R + n] = arr
    win = np.lib.stride_tricks.sliding_window_view(pad, 2 * R + 1)
    ext = win.max(axis=1) if is_high else win.min(axis=1)
    center_is_ext = arr >= ext if is_high else arr <= ext
    first_eq = (np.abs(win - ext[:, None]) < 1e-9).argmax(axis=1)
    flags = center_is_ext & (first_eq == R)
    flags[:R] = False
    flags[n - R:] = False
    return flags


def confirmed_pivot_cumsums(h, l, R):
    """Returns (cs_hi, cs_lo, cs_hi_conf, cs_lo_conf), cumulative counts by bar index.
    cs_*: pivots located at <= i. cs_*_conf: pivots confirmed at <= i (location + R)."""
    n = len(h)
    f_hi = pivot_flags(h, True, R)
    f_lo = pivot_flags(l, False, R)
    cf_hi = np.zeros(n, np.int64)
    cf_lo = np.zeros(n, np.int64)
    ci = np.nonzero(f_hi)[0] + R
    np.add.at(cf_hi, ci[ci < n], 1)
    ci = np.nonzero(f_lo)[0] + R
    np.add.at(cf_lo, ci[ci < n], 1)
    return np.cumsum(f_hi), np.cumsum(f_lo), np.cumsum(cf_hi), np.cumsum(cf_lo)


def yang_zhang(o, h, l, c, w):
    """Yang-Zhang volatility per bar over the w bars ending at t (NaN during warm-up)."""
    o = np.asarray(o, np.float64)
    h = np.asarray(h, np.float64)
    l = np.asarray(l, np.float64)
    c = np.asarray(c, np.float64)
    prev_c = np.concatenate([[np.nan], c[:-1]])
    ovn = pd.Series(np.log(o / prev_c))
    opc = pd.Series(np.log(c / o))
    rs = pd.Series(np.log(h / c) * np.log(h / o) + np.log(l / c) * np.log(l / o))
    k = 0.34 / (1.34 + (w + 1) / (w - 1))
    var = ovn.rolling(w).var(ddof=1) + k * opc.rolling(w).var(ddof=1) + (1 - k) * rs.rolling(w).mean()
    return np.sqrt(var.clip(lower=0)).to_numpy()


def trailing_range_vols(o, h, l, c, w):
    """Parkinson, Garman-Klass, Rogers-Satchell, Yang-Zhang over w bars ending at t."""
    o = np.asarray(o, np.float64)
    h = np.asarray(h, np.float64)
    l = np.asarray(l, np.float64)
    c = np.asarray(c, np.float64)
    pk = pd.Series(np.log(h / l) ** 2 / (4 * np.log(2)))
    gk = pd.Series(0.5 * np.log(h / l) ** 2 - (2 * np.log(2) - 1) * np.log(c / o) ** 2)
    rs = pd.Series(np.log(h / c) * np.log(h / o) + np.log(l / c) * np.log(l / o))
    return {
        "pk": np.sqrt(pk.rolling(w).mean().clip(lower=0)).to_numpy(),
        "gk": np.sqrt(gk.rolling(w).mean().clip(lower=0)).to_numpy(),
        "rs": np.sqrt(rs.rolling(w).mean().clip(lower=0)).to_numpy(),
        "yz": yang_zhang(o, h, l, c, w),
    }


def trailing_bar_metrics(o, h, l, c, v):
    """Per-bar trailing metrics (all causal). Keys match store columns."""
    o = np.asarray(o, np.float64)
    h = np.asarray(h, np.float64)
    l = np.asarray(l, np.float64)
    c = np.asarray(c, np.float64)
    v = np.asarray(v, np.float64)
    atr = atr14(h, l, c)
    sma_vol = pd.Series(v).rolling(20).mean().to_numpy()
    dv = c * v
    dv_med = pd.Series(dv).rolling(63, min_periods=21).median().to_numpy()
    ret1 = np.concatenate([[np.nan], np.diff(c) / c[:-1]])
    with np.errstate(divide="ignore", invalid="ignore"):
        amihud_bar = np.where(dv > 0, np.abs(ret1) / dv, np.nan)
        rvol = np.where(sma_vol > 0, v / sma_vol, np.nan)
    amihud = pd.Series(amihud_bar).rolling(20).mean().to_numpy()
    tv = trailing_range_vols(o, h, l, c, 20)
    return {
        "natr14": atr / c,
        "rvol20": rvol,
        "dv_med63": dv_med,
        "amihud20": amihud,
        "sma_vol20": sma_vol,
        "pk20": tv["pk"],
        "gk20": tv["gk"],
        "rs20": tv["rs"],
        "yz20": tv["yz"],
    }


def fwd_window_metrics(o, h, l, c, v, atr, H, sma_vol20, yz_H):
    """Forward-window metrics for entries t = 0..n-H-1 (arrays of length n-H).
    Returns a dict whose keys are the store column names."""
    o, h, l, c, v, atr, sma_vol20, yz_H = (
        np.asarray(x, np.float64) for x in (o, h, l, c, v, atr, sma_vol20, yz_H)
    )
    n = len(c)
    nv = n - H

    def win(x):  # W[t, k] = x[t+1+k], k in 0..H-1
        return np.lib.stride_tricks.sliding_window_view(x[1:], H)[:nv]

    WO, WH, WL, WC, WV = win(o), win(h), win(l), win(c), win(v)
    prevC = np.lib.stride_tricks.sliding_window_view(c, H)[:nv]      # prevC[t,k] = c[t+k]
    fullC = np.lib.stride_tricks.sliding_window_view(c, H + 1)[:nv]  # c[t..t+H]
    cp, a = c[:nv], atr[:nv]
    ar = np.arange(nv)

    mfe_p = WH.max(1)
    mae_p = WL.min(1)
    dur_p = WH.argmax(1) + 1
    dur_b = WL.argmin(1) + 1
    mfe_atr = (mfe_p - cp) / a
    mae_atr = (mae_p - cp) / a
    cm_h = np.maximum.accumulate(WH, axis=1)
    cm_l = np.minimum.accumulate(WL, axis=1)
    dd_bef = np.where(np.arange(H)[None, :] < dur_p[:, None], cm_h - WL, -np.inf).max(1) / a
    mfe_bb = (cm_h[ar, dur_b - 1] - cp) / a
    mae_bp = (cm_l[ar, dur_p - 1] - cp) / a
    gain = mfe_p - cp
    with np.errstate(divide="ignore", invalid="ignore"):
        gb = np.where(gain / a >= GB_MIN_ATR, (mfe_p - c[H:n]) / gain, np.nan)
    path_len = np.abs(np.diff(fullC, axis=1)).sum(1)
    ret = c[H:n] / cp - 1
    ft = {}
    for m in FT_MULTS:
        hit = WH >= (cp + m * a)[:, None]
        ft[m] = np.where(hit.any(1), hit.argmax(1) + 1, 0)
    r2 = pd.Series(np.diff(np.log(c), prepend=np.nan) ** 2)
    rv = np.sqrt(r2.rolling(H).mean().shift(-H).to_numpy()[:nv])
    return {
        "mfe_pct": mfe_p / cp - 1,
        "mae_pct": mae_p / cp - 1,
        "mfe_atr": mfe_atr,
        "mae_atr": mae_atr,
        "ret_pct": ret,
        "dur_peak": dur_p,
        "dur_bottom": dur_b,
        "vel_pct": (mfe_p / cp - 1) / np.maximum(dur_p, 1),
        "vel_atr": mfe_atr / np.maximum(dur_p, 1),
        "vel_pct_net": ret / H,
        "vel_atr_net": (c[H:n] - cp) / a / H,
        "dd_before_peak_atr": dd_bef,
        "path_eff": np.abs(c[H:n] - cp) / np.maximum(path_len, 1e-12),
        "oc_H": c[H:n] / o[1:nv + 1] - 1,
        "gap_share": np.abs(WO - prevC).sum(1) / (WH - WL).sum(1),
        "up_down_ratio": (WC > WO).sum(1) / np.maximum((WC < WO).sum(1), 1),
        "mfe_before_bottom_atr": mfe_bb,
        "mae_before_peak_atr": mae_bp,
        "payoff_ratio": mfe_atr / np.maximum(np.abs(mae_bp), PAYOFF_FLOOR_ATR),
        "close_giveback": gb,
        "ft_1atr": ft[1.0],
        "ft_1p5atr": ft[1.5],
        "ft_2atr": ft[2.0],
        "fwd_rvol_peak": WV[ar, dur_p - 1] / sma_vol20[:nv],
        "fwd_rv": rv,
        "vol_ratio_fwd": rv / yz_H[:nv],
    }
```

**C2** Run — expected GREEN.
```bash
cd ~/projects/signals/ohlcvchecker && .venv/bin/python -m pytest tests/test_phase1_metrics.py -q 2>&1 | tail -3
```
Expected: `7 passed` (the file has 7 test functions; the output must contain no `failed` or `error`). If `test_fwd_window_hand_checked_t0` fails on one assertion, fix the kernel, not the expected value, unless the hand calculation in the test comment is wrong. Recheck the arithmetic before editing a test.

**C3** Commit: NOT per step. The project rule is one commit per phase gate (Step H5). Work stays uncommitted until approval.

---

## Step D — Recompute the store (`excursions_ext.parquet`)

**D1** Replace `src/phase1_target_eda_ext.py` with exactly this content. Keep the existing `HZ`, `MINB` and `ROOT` names. Note that `vol_reg` cut points remain full-sample (EDA-only, see Risks).
```python
"""Phase 1 (spec-aligned): forward-excursion store over modified-Fibonacci horizons.

Per (market, ticker, date, H in HZ): see docs/metric inventory in
.hermes/plans/2026-11-22_212459-phase1-spec-alignment.md. Kernel: src/phase1_metrics.py.
Regime cut points (vol terciles) are full-sample quantiles: EDA labels, not causal thresholds.
Writes data/processed/excursions_ext.parquet via <out>.tmp then atomic rename.
Usage: .venv/bin/python src/phase1_target_eda_ext.py [--limit N] [--out PATH]
"""
import argparse
import glob
import os
import time

import numpy as np
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq
import yaml

from phase1_metrics import (
    atr14,
    confirmed_pivot_cumsums,
    fwd_window_metrics,
    trailing_bar_metrics,
    yang_zhang,
)

ROOT = os.path.expanduser("~/projects/signals/ohlcvchecker")
CFG = yaml.safe_load(open(f"{ROOT}/config/settings.yaml"))
PROC = os.path.expanduser(CFG["paths"]["processed_dir"])
HZ = [3, 5, 8, 13, 21, 34, 55, 89, 144, 250]
MINB = CFG["data"]["min_history_bars"]
OUT = f"{PROC}/excursions_ext.parquet"
LOG = open(f"{ROOT}/logs/phase1_ext.log", "a")

F32, I16, I8 = pa.float32(), pa.int16(), pa.int8()
SCHEMA = pa.schema([
    ("market", pa.string()), ("ticker", pa.string()), ("date", pa.date32()),
    ("H", I16), ("wd", I8),
    ("mfe_pct", F32), ("mae_pct", F32), ("mfe_atr", F32), ("mae_atr", F32), ("ret_pct", F32),
    ("dur_peak", I16), ("dur_bottom", I16),
    ("vel_pct", F32), ("vel_atr", F32), ("vel_pct_net", F32), ("vel_atr_net", F32),
    ("dd_before_peak_atr", F32), ("path_eff", F32),
    ("oc_H", F32), ("gap_share", F32), ("up_down_ratio", F32),
    ("mfe_before_bottom_atr", F32), ("mae_before_peak_atr", F32),
    ("payoff_ratio", F32), ("close_giveback", F32),
    ("ft_1atr", I16), ("ft_1p5atr", I16), ("ft_2atr", I16),
    ("fwd_rvol_peak", F32), ("fwd_rv", F32), ("vol_ratio_fwd", F32),
    ("piv_hi_win", I16), ("piv_lo_win", I16), ("piv_hi_conf_win", I16), ("piv_lo_conf_win", I16),
    ("piv5_hi_win", I16), ("piv5_lo_win", I16), ("piv5_hi_conf_win", I16), ("piv5_lo_conf_win", I16),
    ("vol_reg", I8), ("trd_reg", I8),
    ("natr14", F32), ("rvol20", F32), ("dv_med63", F32), ("amihud20", F32),
    ("pk20", F32), ("gk20", F32), ("rs20", F32), ("yz20", F32), ("yz_H", F32),
])
TRAILING = ("natr14", "rvol20", "dv_med63", "amihud20", "pk20", "gk20", "rs20", "yz20")


def log(msg):
    print(msg, flush=True)
    LOG.write(f"{msg}\n")
    LOG.flush()


def build_table(cols, nv):
    arrays = {}
    for f in SCHEMA:
        x = cols[f.name]
        if np.ndim(x) == 0:
            x = np.full(nv, x, dtype=object) if pa.types.is_string(f.type) else np.full(nv, x)
        if pa.types.is_string(f.type) or pa.types.is_date32(f.type):
            arrays[f.name] = pa.array(x, type=f.type)
        else:
            arrays[f.name] = pa.array(np.asarray(x).astype(f.type.to_pandas_dtype()), type=f.type)
    return pa.table(arrays, schema=SCHEMA)


def symbol_tables(mkt, sym, df):
    df = df[df["ok"] == True].sort_values("date").reset_index(drop=True)  # noqa: E712
    n = len(df)
    if n < MINB + max(HZ):
        return []
    o, h, l, c, v = (df[k].to_numpy(np.float64) for k in ("open", "high", "low", "close", "volume"))
    tb = trailing_bar_metrics(o, h, l, c, v)
    atr = atr14(h, l, c)
    vol20 = pd.Series(atr / c).rolling(20, min_periods=10).mean().to_numpy()
    q1, q2 = np.nanquantile(vol20, [1 / 3, 2 / 3])
    vol_reg = np.where(np.isnan(vol20), -1,
                       (vol20 > q2).astype(int) * 2 + ((vol20 > q1) & (vol20 <= q2)).astype(int))
    sma100 = pd.Series(c).rolling(100, min_periods=50).mean().to_numpy()
    trd_reg = np.where(np.isnan(sma100), 0,
                       np.where(c > sma100 * 1.02, 1, np.where(c < sma100 * 0.98, -1, 0)))
    CS = {R: confirmed_pivot_cumsums(h, l, R) for R in (3, 5)}
    wd = pd.to_datetime(df["date"]).dt.weekday.to_numpy()
    dates = df["date"].to_numpy()
    out = []
    for H in HZ:
        nv = n - H
        if nv <= 0:
            continue
        yzH = yang_zhang(o, h, l, c, H)
        cols = dict(fwd_window_metrics(o, h, l, c, v, atr, H, tb["sma_vol20"], yzH))
        for k in TRAILING:
            cols[k] = tb[k][:nv]
        cols["yz_H"] = yzH[:nv]
        cols.update(market=mkt, ticker=sym, date=dates[:nv], H=H, wd=wd[:nv],
                    vol_reg=vol_reg[:nv], trd_reg=trd_reg[:nv])
        for R, pfx in ((3, "piv"), (5, "piv5")):
            hi, lo, hi_c, lo_c = CS[R]
            cols[f"{pfx}_hi_win"] = hi[H:n] - hi[:nv]
            cols[f"{pfx}_lo_win"] = lo[H:n] - lo[:nv]
            cols[f"{pfx}_hi_conf_win"] = hi_c[H:n] - hi_c[:nv]
            cols[f"{pfx}_lo_conf_win"] = lo_c[H:n] - lo_c[:nv]
        out.append(build_table(cols, nv))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--out", default=OUT)
    args = ap.parse_args()
    t0 = time.time()
    files = sorted(glob.glob(f"{PROC}/market=*/symbol=*.parquet"))
    if args.limit:
        files = files[: args.limit]
    tmp = args.out + ".tmp"
    writer = pq.ParquetWriter(tmp, SCHEMA, compression="zstd")
    log(f"START_UTC={time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())} files={len(files)} HZ={HZ} out={args.out}")
    nrows = 0
    for i, f in enumerate(files):
        sym = os.path.basename(f).removeprefix("symbol=").removesuffix(".parquet")
        mkt = os.path.basename(os.path.dirname(f)).removeprefix("market=")
        for t in symbol_tables(mkt, sym, pq.read_table(f).to_pandas()):
            writer.write_table(t)
            nrows += t.num_rows
        if (i + 1) % 100 == 0:
            log(f"{i + 1}/{len(files)} rows={nrows:,} {time.time() - t0:.0f}s")
    writer.close()
    os.replace(tmp, args.out)
    log(f"END_UTC={time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())} rows={nrows:,} {time.time() - t0:.0f}s -> {args.out}")


if __name__ == "__main__":
    main()
```

**D2** Benchmark on 20 symbols, scratch output only.
```bash
cd ~/projects/signals/ohlcvchecker && time .venv/bin/python src/phase1_target_eda_ext.py --limit 20 --out /home/yycuser/.hermes/cache/scratch/bench.parquet
```
Expected: final log line `END_UTC=... rows=<N> <T>s -> /home/yycuser/.hermes/cache/scratch/bench.parquet`, with N > 0. Pacing rule: extrapolate `T * 1184 / 20`. If the extrapolation exceeds 15 minutes, stop and ask the user before the full run (credit pacing). Delete the scratch file after the benchmark: `rm /home/yycuser/.hermes/cache/scratch/bench.parquet`.

**D3** Full run (≈ same order as the old 130 s if the benchmark agrees; single process, so one core).
```bash
cd ~/projects/signals/ohlcvchecker && .venv/bin/python src/phase1_target_eda_ext.py
```
Expected final line: `END_UTC=... rows=43,608,192 ... -> .../data/processed/excursions_ext.parquet`. If `rows` differs, the cause must be explained (Step 0.3 zero-volume filter) before continuing. If the run exceeds 30 min, pause and report.

**D4** Write `tests/test_store_bruteforce.py` with exactly this content, then run it.
```python
import os

import numpy as np
import pyarrow.compute as pc
import pyarrow.dataset as ds
import pyarrow.parquet as pq
import pytest

ROOT = os.path.expanduser("~/projects/signals/ohlcvchecker")
PROC = f"{ROOT}/data/processed"
STORE = f"{PROC}/excursions_ext.parquet"

pytestmark = pytest.mark.skipif(not os.path.exists(STORE), reason="store not built")


def _bars(mkt, sym):
    b = pq.read_table(f"{PROC}/market={mkt}/symbol={sym}.parquet").to_pandas()
    return b[b["ok"] == True].sort_values("date").reset_index(drop=True)  # noqa: E712


@pytest.mark.parametrize("t,H", [(500, 3), (1000, 21), (3000, 144)])
def test_store_matches_bruteforce(t, H):
    b = _bars("USD", "AAPL")
    hi = b["high"].to_numpy(float)
    lo = b["low"].to_numpy(float)
    c = b["close"].to_numpy(float)
    d = b["date"].iloc[t]
    mfe_pct = hi[t + 1:t + H + 1].max() / c[t] - 1
    dur_peak = int(np.argmax(hi[t + 1:t + H + 1])) + 1
    path = np.abs(np.diff(c[t:t + H + 1])).sum()
    path_eff = abs(c[t + H] - c[t]) / path
    tbl = ds.dataset(STORE).to_table(filter=(
        (ds.field("market") == "USD") & (ds.field("ticker") == "AAPL")
        & (ds.field("H") == H) & (ds.field("date") == d)))
    assert tbl.num_rows == 1
    row = tbl.to_pylist()[0]
    assert row["mfe_pct"] == pytest.approx(mfe_pct, rel=1e-5, abs=1e-6)
    assert row["dur_peak"] == dur_peak
    assert row["path_eff"] == pytest.approx(path_eff, rel=1e-4, abs=1e-6)


def test_path_eff_is_dimensionless_and_decays_with_horizon():
    t = ds.dataset(STORE).to_table(columns=["H", "path_eff"], filter=ds.field("H").isin([3, 250]))
    med3 = np.median(t.filter(pc.equal(t["H"], 3))["path_eff"].to_numpy())
    med250 = np.median(t.filter(pc.equal(t["H"], 250))["path_eff"].to_numpy())
    assert 0.2 < med3 < 0.8, med3
    assert med250 < 0.2, med250
```
Run:
```bash
cd ~/projects/signals/ohlcvchecker && .venv/bin/python -m pytest tests/test_store_bruteforce.py -q 2>&1 | tail -3
```
Expected: `4 passed`. Also run the demonstration that the old store was wrong (once, read-only, against the archived file): `.venv/bin/python -c "import pyarrow.dataset as ds, pyarrow.compute as pc; t=ds.dataset('data/processed/archive/2026-11-22/excursions_ext.parquet').to_table(columns=['H','path_eff'], filter=ds.field('H')==3); import numpy as np; print(np.median(t['path_eff'].to_numpy()))"` Expected: a value near 0.014 (matches the old EDA report). This confirms the bug diagnosis.

**D5** Store sanity (read-only).
```bash
cd ~/projects/signals/ohlcvchecker && .venv/bin/python -c "
import pyarrow.dataset as ds, pyarrow.compute as pc
t=ds.dataset('data/processed/excursions_ext.parquet')
print('rows', t.count_rows())
print('cols', len(t.schema.names))
for c in ['mfe_atr','vel_atr','payoff_ratio','close_giveback','gap_share','vol_ratio_fwd','yz20']:
    col=t.to_table(columns=[c]).column(c)
    print(c, 'nulls', col.null_count)
"
```
Expected: `rows 43608192` (or the explained count), `cols 50`, and `mfe_atr nulls 0`, `vel_atr nulls 0`, `payoff_ratio nulls 0`. Nulls are allowed for `close_giveback` (NaN when gain < 0.1 ATR), `vol_ratio_fwd` and `yz20` (warm-up). Record the actual counts in the report.

---

## Step E — Summary tables (read first: `src/phase1_summary_ext.py`)

**E1** Read `src/phase1_summary_ext.py` in full. Required changes:
- Replace `vel_atr_bar`/`vel_pct_bar` with `vel_atr_net`/`vel_pct_net`.
- Add `vel_atr` and `vel_pct` (spec) to the velocity block.
- Keep the existing output filenames: `reports/phase1_horizon_summary_ext.csv`, `reports/phase1_regime_summary_ext.csv`, `reports/phase1_pivot_summary_ext.csv`.
- Add `reports/phase1_metrics_summary.csv` with one row per (market, H, regime) and columns: median and P12.5/P25/P75/P87.5 of `mfe_atr`, `mae_atr`, `mae_before_peak_atr`, `payoff_ratio`, `close_giveback`; medians of `oc_H`, `gap_share`, `up_down_ratio`, `path_eff`; `P(ft_1atr>0)`, `P(ft_1p5atr>0)`, `P(ft_2atr>0)`; `boundary_rate = mean(dur_peak == H)`.
- Regimes for the summary: keep all codes (`all`, `vol0`, `vol1`, `vol2`, `trd-1`, `trd0`, `trd1`) and add `mwf` (`wd` in {0,2,4}) and `tue_thu` (`wd` in {1,3}).

Verify:
```bash
cd ~/projects/signals/ohlcvchecker && .venv/bin/python src/phase1_summary_ext.py && head -3 reports/phase1_metrics_summary.csv && wc -l reports/phase1_metrics_summary.csv
```
Expected: the CSV header line includes `mae_before_peak_atr` and `boundary_rate`; line count = 1 + (2 markets × 10 H × 9 regimes) = 181 rows plus header (i.e. `wc -l` prints 181 if the market set is exactly USD and CAD with all rows present; otherwise state the actual count and why).

---

## Step F — Prep layer (read first: `src/phase1_viz_prep_ext.py`)

**F1** Read `src/phase1_viz_prep_ext.py` in full. Reuse its helpers (`write_pq`, `box`, `rate_ge`, `bin_geom`, `assemble`). Do not re-implement them. Replace its `atr14`/`pivot_flags` copies with imports from `phase1_metrics`.

Target output contract, all under `data/processed/viz_prep/` (delete the old prep files; the archive has them):

| File | Content |
|---|---|
| `liquidity.parquet` | `market, ticker, date, liq_pct`. `liq_pct` = rank of `dv_med63` within (market, date), in (0,1]. Built from `H==3` rows of the store (one row per bar). Causal: trailing value at t, cross-section at t. |
| `hist.parquet` | Long: `H, regime, liq, market, scale, metric ∈ {mfe,mae}, bin_lo, bin_hi, count`. Fixed bins via `bin_geom` on [P0.5, P99.5] per (H, scale, metric). |
| `quantiles.parquet` | `H, regime, liq, market, scale, metric ∈ {mfe, mae, mae_before_peak}, q ∈ {0.05,0.125,0.25,0.5,0.75,0.875,0.95}, value`. |
| `rates.parquet` | Empirical hit rates for hover readouts: `H, regime, liq, market, scale, threshold, P(metric >= threshold)` for thresholds at the P25, P50, P75, P87.5 values. |
| `dur.parquet` | `H, regime, liq, market, k (1..H), n_peak, n_bottom`. Bars-to-peak and bars-to-bottom counts. `boundary_rate` derivable as `n_peak[k==H]/sum`. |
| `vel.parquet` | 2D heatmap counts of `(vel_atr, path_eff)` on a 40×40 grid per (H, regime, market); violin sample ≤ 20,000 rows per (H, regime, market) of `vel_atr`, `path_eff`, `close_giveback`. |
| `candle_slices.parquet` and `episodes.parquet` | Panel 5 bars and the five episodes (see G2). |
| `meta.json` | Generated UTC, source file path, row counts, regime and liquidity definitions. |

Regime keys (spec, Panel dropdown): `all` (all bars), `low_vol` (`vol_reg==0`), `high_vol` (`vol_reg==2`), `uptrend` (`trd_reg==1`), `down_chop` (`trd_reg` in {-1,0}), `mwf` (`wd` in {0,2,4}). Summary tables (Step E) keep the richer set.

Liquidity keys: `all`, `top50` (`liq_pct >= 0.5`), `top25` (`liq_pct >= 0.75`).

Scale keys: `pct` (`mfe_pct`, `mae_pct`), `atr` (`mfe_atr`, `mae_atr`), `yz` (`mfe_pct / yz20`, `mae_pct / yz20`; NaN if `yz20 <= 0`). Note: `yz` uses 1-bar YZ volatility without sqrt(H) scaling. This is a per-bar multiple, not a horizon-scaled one.

Verification (must pass before Step G):
```bash
cd ~/projects/signals/ohlcvchecker && .venv/bin/python src/phase1_viz_prep_ext.py --force && .venv/bin/python -c "
import pyarrow.parquet as pq
for f in ['liquidity','hist','quantiles','rates','dur','vel','candle_slices','episodes']:
    t=pq.read_table(f'data/processed/viz_prep/{f}.parquet'); print(f, t.num_rows, t.num_columns)
"
```
Expected: each file exists, `liquidity` > 0 rows, `hist`/`quantiles`/`rates` non-empty. Also rerun the prep's own verification function (the spot-check at the end of `phase1_viz_prep_ext.py`, "independent raw read") and expect it to report matches.

---

## Step G — Dashboards (read first: `src/phase1_viz_build_ext.py`, `src/phase1_viz_candles.py`, `src/phase1_viz_verify_ext.py`)

**G1 — `reports/viz/phase_1_dashboard.html` (new, spec Panels 1–4).** Single file, plotly.js from CDN, native `updatemenus` dropdowns, data embedded as JSON. Controls (exactly these):
- Horizon H: `3, 5, 8, 13, 21, 34, 55, 89, 144, 250`.
- Scale: `% change` (`pct`), `ATR multiples` (`atr`), `YZ-20 multiples` (`yz`).
- Regime: `All bars`, `Low vol`, `High vol`, `Uptrend`, `Downtrend/chop`, `MWF anchors`.
- Liquidity: `All`, `Top 50% dollar vol`, `Top 25% dollar vol`.
- Market: `USD`, `CAD`, `Both` (keep, since the spec did not drop it).

Panels:
1. Excursion histogram: `go.Histogram`-style bars from `hist.parquet` for MFE and MAE, `vrect` shading for P25–P75 (middle 50%), P12.5–P87.5 (middle 75%), and outer edges. Hover shows threshold values from `quantiles.parquet` and `P(>=threshold)` from `rates.parquet`.
2. Horizon scaling fan: `go.Scatter` lines over H = 3..250 for P12.5, P25, P50, P75, P87.5 of `mfe`, `mae`, `mae_before_peak`, for the active scale/regime/liquidity/market.
3. Duration and boundary pile-up: bar chart of `n_peak` and `n_bottom` by k = 1..H, with a marker on k = H showing the boundary share.
4. Velocity vs path efficiency: `go.Heatmap` 2D density of `(vel_atr, path_eff)` plus `go.Violin` of `vel_atr` and `close_giveback` from the sampled rows.

**G2 — `reports/viz/phase_1_candles_extrema.html` (rebuilt, spec Panel 5).** Candlestick + volume + RVOL subplot. Dropdown of exactly five episode types (replacing the existing 12-episode list):
1. `Median middle-50%`: entry with `mfe_atr` closest to the H=21 USD median, ties broken by ticker then date.
2. `Clean upper-edge breakout`: `mfe_atr >= P87.5` and `dd_before_peak_atr <= P25` (H=21).
3. `High-heat MAE before peak`: `mae_before_peak_atr <= P12.5` and `mfe_atr >= P50` (H=21).
4. `Choppy giveback`: `close_giveback >= P87.5` among rows with `mfe_atr >= P50` and `path_eff <= P25` (H=21).
5. `Gap spike`: `gap_share >= P87.5` (H=21) with `mfe_atr >= P50`.

Selection: for each rule, candidates sorted by (market, ticker, date); pick one with `numpy.random.default_rng(42)`. Record the chosen (market, ticker, date) in `episodes.parquet`.

Overlays: anchor Close[t], Peak_H and Bottom_H markers, dashed duration connectors (t→peak bar, t→bottom bar), MAE_before_Peak floor line, and pivot markers for R=3 and R=5 (toggle), computed with `pivot_flags` at confirmed bar i+R (no look-ahead).

**G3 — Remove the old dashboard.** `reports/viz/phase_1_target_eda.html` is replaced by `phase_1_dashboard.html`. Delete the live file (the archive has it): `rm reports/viz/phase_1_target_eda.html`. Update `reports/index.html` to link the two new files and remove the old link.

**G4 — Verify.** Update `src/phase1_viz_verify_ext.py` expectations to the new dropdown sets (10 H × 3 scales × 6 regimes × 3 liquidity × 3 markets). Then:
```bash
cd ~/projects/signals/ohlcvchecker && .venv/bin/python src/phase1_viz_build_ext.py && .venv/bin/python src/phase1_viz_verify_ext.py && ls -la reports/viz/phase_1_*.html
```
Expected: the verify script ends with `PASS` (no `FAIL` lines); two HTML files listed, each under 2.5 MB.

**G5 — Browser render check.** Use `browser_exec` with `new_tab('file:///home/yycuser/projects/signals/ohlcvchecker/reports/viz/phase_1_dashboard.html')`, then `wait_for_load()`, then `capture_screenshot()`. Check `js('document.querySelectorAll(".plotly").length')` ≥ 4 for the dashboard (four panels) and ≥ 2 for the candle file. Check `js('window.__errors || []')` is empty after switching H to 250 via the dropdown (`js` to call `Plotly.relayout` or equivalent). Expected: screenshots show four charts and the dropdowns; no blank panels.

---

## Step H — Docs, config, gate

**H1** Overwrite `reports/01_target_eda.md`. Required sections, in order:
1. Scope and data (1,184 symbols as of the refresh, last date 2026-11-20; state the usable count from the store, do not copy the old 1,060).
2. Metric definitions table (copy from this plan's inventory).
3. Results: horizon table (MFE/MAE quantiles per H, USD and CAD), frequent-thresholds table, middle-band table, duration and velocity table with the corrected `path_eff`, pivot summary, regime and MWF summary, liquidity-tier summary.
4. Corrections log: `path_eff` unit fix (old medians were wrong), velocity redefinition, zero-volume filter result, regime-threshold leakage note.
5. Gate 1 status: reopened, pending re-approval.

Every number in that file must come from `reports/phase1_*.csv` or `reports/phase1_metrics_summary.csv`. Quote the CSV path next to each table.

**H2** Update `docs/DESIGN.md`:
- Phase map row for Phase 1: status `reopened 2026-11-22 — pending re-approval`.
- Decision log: add a row `| Gate 1 (reopened 2026-11-22) | Spec alignment: 10 Fibonacci horizons, spec velocity primary (vel_atr), path_eff unit fix, new metric set (see reports/01_target_eda.md). Phase 2 waits for re-approval. |`
- Data refresh row: `1,184 symbols thru 2026-11-20` stays as is.

**H3** Update `config/settings.yaml` `target_eda.horizons_bars` to `[3, 5, 8, 13, 21, 34, 55, 89, 144, 250]` and add `pivot_R: [3, 5]`. Verify: `.venv/bin/python -c "import yaml; print(yaml.safe_load(open('config/settings.yaml'))['target_eda']['horizons_bars'])"` → `[3, 5, 8, 13, 21, 34, 55, 89, 144, 250]`.

**H4** Final test run.
```bash
cd ~/projects/signals/ohlcvchecker && .venv/bin/python -m pytest -q 2>&1 | tail -3
```
Expected: `11 passed` = 7 unit tests (B3) + 4 store tests (D4, one test function parametrized over 3 cases plus the dimension test), no failures. The store tests skip only if the store is absent.

**H5 — HITL gate. STOP here.** Report to the user in chat: row count, the corrected path_eff medians at H=3 and H=250, the new vs old velocity medians at H=21, the regime and liquidity tier sizes, the dashboard paths, and the test counts. Do not commit yet.

After approval only:
```bash
cd ~/projects/signals/ohlcvchecker && git status --short && git add src/phase1_metrics.py src/phase1_target_eda_ext.py src/phase1_summary_ext.py src/phase1_viz_prep_ext.py src/phase1_viz_build_ext.py src/phase1_viz_candles.py src/phase1_viz_verify_ext.py tests pytest.ini reports docs config && git commit -m "phase-1: spec alignment (v2 metrics, path_eff unit fix, dashboard split)"
```
Expected: git shows the commit; `opencode.json` and `.hermes/plans/` are NOT staged. Check with `git status --short` after the commit (only `?? opencode.json` and `?? .hermes/`).

Do not run `git push`.

---

## Tests / validation summary

| Check | Command | Expected |
|---|---|---|
| Kernel unit tests | `.venv/bin/python -m pytest tests/test_phase1_metrics.py -q` | all pass |
| Store vs brute force | `.venv/bin/python -m pytest tests/test_store_bruteforce.py -q` | all pass |
| path_eff dimension | D4 demo on archive | old median ≈ 0.014 at H=3 (bug confirmed); new median in (0.2, 0.8) |
| Row count | D5 | 43,608,192 unless explained |
| Summary | E1 | `reports/phase1_metrics_summary.csv` exists, header correct |
| Prep | F1 | all viz_prep files present |
| Dashboard verify | G4 | `PASS` |
| Browser | G5 | four charts render, no JS errors |

## Risks, tradeoffs, open questions

1. **Regime leakage (EDA only).** `vol_reg` cut points use full-sample terciles. Decision: keep for EDA, label as such in the docs. Phase 2 must not use `vol_reg` as a feature without a causal (expanding) threshold. Open question for the user: switch to expanding-rank thresholds now?
2. **Percentile first-touch barriers not built.** The spec asks for first-touch at P75/P87.5 barriers. These need the distribution first (a second pass). This plan builds ATR-multiple barriers only (1, 1.5, 2 ATR). Open question: build the second pass now, or defer to Phase 2?
3. **Entry at Close[t] is not tradable for a signal computed at that close.** The plan keeps Close[t] per the spec. A next-open entry variant is NOT built here. Open question: add it?
4. **Adjustment and survivorship unverified.** Raw bars have no documented split/dividend adjustment. The audit found 713 events with |ret| > 50%. The universe looks like current listings. Neither is checked in this plan. Before any tail threshold is locked, check the largest |ret| events for split signatures. This is an additional read-only task, not in the steps above.
5. **Multiple comparisons.** The dashboard dropdown offers 10 H × 3 scales × 6 regimes × 3 liquidity × 3 markets. Choosing a "sweet spot" by eye is the main overfitting risk. Pre-register: the gate criteria in H1 must be written before reading the dashboard.
6. **Compute and credit pacing.** The old run was 130 s. The new kernel adds rolling variance, median and per-H Yang-Zhang, so runtime is unknown until the D2 benchmark. Sequential single process (one core). If the benchmark extrapolates above 15 min, pause and ask (host rule: ≥ 1 core-h bursts need 30 min idle after).
7. **Disk.** Current free space 61 GB. The new parquet (~50 columns) is estimated at a few GB. The archive copy is 2.2 GB. Confirm `df -h ~/projects` before D3.
8. **Git size.** The archived HTML (~2 MB) is tracked under `reports/archive/` if committed. Acceptable; say so if you prefer to exclude it.
9. **Commit deviation.** No intermediate commits. The project rule is one commit per phase gate, so work stays uncommitted until H5 approval.
10. **Dashboard spec ambiguity.** The spec's "Downtrend/Chop" is treated as one bucket (`trd_reg` in {-1,0}). The spec's "Yang-Zhang multiples" is treated as `mfe_pct / yz20` (1-bar vol, no sqrt(H)). If you want horizon-scaled YZ units, say so before Step F.
11. **Files not read in full.** Steps E–G reference three large viz/summary files that were not read while writing this plan. Step 0 and each step say "read first". If the existing structure forces a different split, record the deviation in the report, not silently.

## Estimated effort (focused implementer time, excluding compute)

- Steps 0–C: about 1–1.5 h (kernel and tests are the careful part).
- Step D: about 30 min plus the full compute run.
- Steps E–F: about 2–3 h (reading the 500-line prep file).
- Step G: about 2–3 h (dashboards and verification).
- Step H: about 1 h.
