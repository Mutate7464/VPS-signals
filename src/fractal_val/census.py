"""WI-107 / D-031 Task A5+A6 — Stage-1 census, mechanical drop rules, STOP check.

Per (market, N): counts, events/yr, overlap rate, duration, swing size pre/post filter (%
and ATR), middle-50/75% shares, +/-5%/10% base rates, class balance at the primary vertical,
the pre-event profile at bars -20..0, MFE/MAE and time-to-barrier, Ljung-Box (lags 20-40),
ADF and KPSS -- pooled and split by vol tercile (G4: ATR%(14) at the confirmation bar,
thresholds pooled within market), sector, year and the 2021-01-01 halves (G5).

Drop rules (per window, primary vertical, pooled within market): <30 events/yr -> diagnostic;
pre-filter median <0.5 ATR -> diagnostic; +5% base-rate year chi2 p<0.01 -> excluded from the
primary model. STOP triggers 1-5 fire on a majority of the 10 ladder windows (n//2+1 = 6 or
more); every evaluated window appends one TrialsLedger row, failures included. Cutoff-guarded
reads, symbol-sequential, float32, n_jobs=2, no secrets, no live trading.
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats
from statsmodels.stats.diagnostic import acorr_ljungbox
from statsmodels.tsa.stattools import adfuller, kpss

from .events import atr_wilder, find_fractals
from .guard import CUTOFF, RAW_ROOT, REPO_ROOT, read_raw
from .labels import PRIMARY_VERTICAL, build_labels
from .ledger import LEDGER_PATH, TrialsLedger

LADDER = (3, 5, 8, 13, 21, 34, 55, 89, 144, 233)
SECTOR_MAP_PATH = REPO_ROOT / "config" / "sector_map.csv"
MIN_EVENTS_PER_YEAR, MIN_PRE_FILTER_ATR, YEAR_CHI2_P = 30.0, 0.5, 0.01
YEAR_SPLIT, CLASS_SHARE_MAX, SPARSE_YEAR_EVENTS = pd.Timestamp("2021-01-01"), 0.80, 10
BASE_RATE_P5, BASE_RATE_P10 = 0.05, 0.10
PROFILE_OFFSETS, LB_LAGS, TERCILES = tuple(range(-20, 1)), (20, 25, 30, 35, 40), ("low", "mid", "high")
STATUS_KEEP, STATUS_DIAGNOSTIC, STATUS_EXCLUDE = "keep", "diagnostic", "exclude"
EVENT_ROW_COLUMNS = ["symbol", "N", "event_date", "side", "swing_i", "swing_size_pct", "swing_size_atr",
                     "pre_filter", "atr_pct", "sector", "year", "label", "mfe", "mae", "bars_to_touch",
                     "censored"] + [f"pre_ret_{o}" for o in PROFILE_OFFSETS]


def collect_events(df, N, *, vertical=PRIMARY_VERTICAL, sector="unmapped", cutoff=CUTOFF):
    """One row per published fractal for one symbol/window, primary-vertical labels joined.

    ``pre_ret_k = log(close[c+k]/close[c])`` at the confirmation bar ``c = swing_i + N``.
    """
    ev = find_fractals(df, N, cutoff=cutoff)
    if ev.empty:
        return pd.DataFrame(columns=EVENT_ROW_COLUMNS)
    bars = df.sort_values("date", kind="mergesort").reset_index(drop=True)
    close, c = bars["close"].astype("float64").to_numpy(), ev["swing_i"].to_numpy("int64") + N
    stamp = pd.to_datetime(ev["event_date"])
    out = pd.DataFrame({
        "symbol": ev["symbol"].astype(str).to_numpy(), "N": np.full(len(ev), int(N), dtype="int64"),
        "event_date": stamp.to_numpy(), "side": ev["side"].to_numpy(), "swing_i": ev["swing_i"].to_numpy(),
        "swing_size_pct": ev["swing_size_pct"].to_numpy(), "sector": sector, "year": stamp.dt.year.to_numpy(),
        "swing_size_atr": ev["swing_size_atr"].to_numpy(), "pre_filter": ev["pre_filter"].to_numpy(),
        "atr_pct": (atr_wilder(bars).to_numpy()[c] / close[c]).astype("float32")})
    jj = c[:, None] + np.asarray(PROFILE_OFFSETS)
    prof = np.where(jj >= 0, np.log(close[np.clip(jj, 0, len(close) - 1)] / close[c][:, None]), np.nan)
    out[[f"pre_ret_{o}" for o in PROFILE_OFFSETS]] = prof.astype("float32")
    lab = build_labels(ev[ev["pre_filter"]], bars, N, verticals=[vertical], cutoff=cutoff)[
        ["symbol", "event_date", "label", "mfe", "mae", "bars_to_touch", "censored"]]
    out = out.merge(lab, on=["symbol", "event_date"], how="left")[EVENT_ROW_COLUMNS]
    out["pre_filter"] = out["pre_filter"].astype(bool)
    return out


def _rows(rows, labelled=False) -> pd.DataFrame:
    """Post-filter events (defensive: a concat can leave ``pre_filter`` as object);
    ``labelled=True`` additionally drops unlabelled and right-censored rows."""
    post = rows[rows["pre_filter"].astype(bool)]
    if not labelled:
        return post
    return post[post["label"].notna() & ~post["censored"].fillna(False).astype(bool)]


def _finite(values) -> np.ndarray:
    arr = pd.to_numeric(pd.Series(values), errors="coerce").to_numpy("float64")
    return arr[np.isfinite(arr)]


def _stat(values, how="median") -> float:
    arr = _finite(values)
    return (float(arr.mean()) if how == "mean" else float(np.median(arr))) if len(arr) else np.nan


def swing_stats(post, vertical=PRIMARY_VERTICAL) -> tuple:
    """(overlap rate of the ``[c+1, c+vertical]`` label windows, median swing duration in bars)."""
    if len(post) == 0:
        return np.nan, np.nan
    c = post["swing_i"].to_numpy("int64") + post["N"].to_numpy("int64")
    sym, idx, gaps = post["symbol"].to_numpy(), post["swing_i"].to_numpy("int64"), []
    flag = np.zeros(len(post), bool)
    for name in np.unique(sym):
        loc = np.flatnonzero(sym == name)
        order = loc[np.argsort(c[loc], kind="mergesort")]
        gaps.append(np.diff(np.sort(idx[loc])))
        for k in range(1, len(order)):
            if c[order[k]] <= c[order[k - 1]] + vertical:
                flag[order[k]] = flag[order[k - 1]] = True
    gaps = [d for d in gaps if len(d)]
    return float(flag.mean()), float(np.median(np.concatenate(gaps))) if gaps else np.nan


def year_chi2(rows) -> tuple:
    """(+5% base-rate year-homogeneity chi2 p, hits, n); years with <10 events merge."""
    post = _rows(rows)
    if len(post) == 0:
        return np.nan, 0, 0
    hits = post["swing_size_pct"].to_numpy("float64") >= BASE_RATE_P5
    year = post["year"].to_numpy()
    counts = pd.Series(year).value_counts()
    sparse = set(counts[counts < SPARSE_YEAR_EVENTS].index.tolist())
    table = pd.crosstab(np.array(["sparse" if y in sparse else str(y) for y in year]), hits)
    if table.shape[0] < 2 or table.shape[1] < 2:
        return np.nan, int(hits.sum()), int(len(hits))
    return float(stats.chi2_contingency(table.to_numpy("float64"))[1]), int(hits.sum()), int(len(hits))


def _ts_tests(series) -> dict:
    """Ljung-Box (lags 20-40, minimum p), ADF and KPSS p-values of the event series."""
    out = {"lb_p_min": np.nan, "lb_lag_min": np.nan, "adf_p": np.nan, "kpss_p": np.nan}
    arr = _finite(series)
    if len(arr) < 30:
        return out
    try:
        p = acorr_ljungbox(arr, lags=list(LB_LAGS), return_df=True)["lb_pvalue"].to_numpy()
        out["lb_p_min"], out["lb_lag_min"] = float(np.nanmin(p)), float(LB_LAGS[int(np.nanargmin(p))])
        out["adf_p"] = float(adfuller(arr, autolag="AIC", result_object=False)[1])
        out["kpss_p"] = float(kpss(arr, regression="c", nlags="auto", result_object=False)[1])
    except Exception:
        pass
    return out


def _metrics(rows, *, market, N, split_type, split_value, span_years, vertical=PRIMARY_VERTICAL) -> dict:
    """All census metrics for one subset of event rows (one summary row)."""
    post = _rows(rows).sort_values("event_date", kind="mergesort")
    lab, n = _rows(post, labelled=True), len(_rows(rows))
    span = float(span_years) if span_years and span_years > 0 else np.nan
    sizes = _finite(post["swing_size_atr"])
    row = {"market": market, "N": int(N), "vertical": int(vertical), "split_type": split_type,
           "split_value": str(split_value), "n_symbols": int(rows["symbol"].nunique()),
           "n_events_pre": int(len(rows)), "n_events": n, "labelled_n": int(len(lab)),
           "censored_n": int(post["censored"].fillna(False).astype(bool).sum()),
           "events_per_year": n / span if np.isfinite(span) else np.nan,
           "base_rate_p5": _stat(post["swing_size_pct"] >= BASE_RATE_P5, "mean") if n else np.nan,
           "base_rate_p10": _stat(post["swing_size_pct"] >= BASE_RATE_P10, "mean") if n else np.nan}
    row["overlap_rate"], row["duration_median"] = swing_stats(post) if n else (np.nan, np.nan)
    med = {"swing_atr_pre_med": (rows, "swing_size_atr"), "swing_atr_post_med": (post, "swing_size_atr"),
           "swing_pct_pre_med": (rows, "swing_size_pct"), "swing_pct_post_med": (post, "swing_size_pct"),
           "mfe_med": (lab, "mfe"), "mae_med": (lab, "mae"), "bars_to_touch_med": (lab, "bars_to_touch")}
    row.update({key: _stat(frame[col]) for key, (frame, col) in med.items()})
    q = np.percentile(sizes, [12.5, 25, 75, 87.5]) if len(sizes) >= 4 else None
    row["share_mid50"] = float(((sizes >= q[1]) & (sizes <= q[2])).mean()) if q is not None else np.nan
    row["share_mid75"] = float(((sizes >= q[0]) & (sizes <= q[3])).mean()) if q is not None else np.nan
    vc = lab["label"].value_counts(normalize=True) if len(lab) else {}
    row.update({"cls_plus": float(vc.get(1.0, 0.0)), "cls_minus": float(vc.get(-1.0, 0.0)),
                "cls_zero": float(vc.get(0.0, 0.0))})
    row.update(_ts_tests(post["side"].to_numpy("float64") * post["swing_size_pct"].to_numpy("float64")))
    row["year_chi2_p"], row["year_chi2_hits"], row["year_chi2_n"] = year_chi2(rows)
    row.update({f"pre_ret_{o}": _stat(post[f"pre_ret_{o}"], "mean") for o in PROFILE_OFFSETS})
    return row


def window_summary(rows, *, market, span_years, ladder=LADDER, vertical=PRIMARY_VERTICAL) -> pd.DataFrame:
    """Census table: one row per (N, split) -- pooled, vol tercile, sector, year, half."""
    out = []
    for N in ladder:
        w = rows[rows["N"] == N]
        base = {"market": market, "N": N, "span_years": span_years, "vertical": vertical}
        out.append(_metrics(w, split_type="pooled", split_value="all", **base))
        post, atr = _rows(w), _finite(_rows(w)["atr_pct"])
        parts = [w.assign(split_type="sector", split_value=w["sector"].astype(str)),
                 w.assign(split_type="year", split_value=w["year"].astype(str)),
                 w.assign(split_type="half",
                          split_value=np.where(w["event_date"] < YEAR_SPLIT, "pre_2021", "post_2021"))]
        if len(atr) >= 3:
            q = np.percentile(atr, [100.0 / 3.0, 200.0 / 3.0])
            band = np.where(post["atr_pct"] <= q[0], "low", np.where(post["atr_pct"] <= q[1], "mid", "high"))
            parts.append(post.assign(split_type="vol_tercile", split_value=band))
        for part in parts:
            for (kind, value), group in part.groupby(["split_type", "split_value"], sort=True):
                out.append(_metrics(group, split_type=kind, split_value=value, **base))
    return pd.DataFrame(out)


def drop_verdicts(summary, *, ladder=LADDER) -> pd.DataFrame:
    """Mechanical keep/diagnostic/exclude verdict per window (one row per ladder N)."""
    pooled, rows = summary[summary["split_type"] == "pooled"], []
    for N in ladder:
        sel = pooled[pooled["N"] == N]
        r = sel.iloc[0] if len(sel) else None
        epy = float(r["events_per_year"]) if r is not None else np.nan
        size = float(r["swing_atr_pre_med"]) if r is not None else np.nan
        p = float(r["year_chi2_p"]) if r is not None else np.nan
        reasons = []
        if not (np.isfinite(epy) and epy >= MIN_EVENTS_PER_YEAR):
            reasons.append("events_per_year<30")
        if not (np.isfinite(size) and size >= MIN_PRE_FILTER_ATR):
            reasons.append("pre_filter_median<0.5ATR")
        status = STATUS_DIAGNOSTIC if reasons else STATUS_KEEP
        if not np.isfinite(p):
            reasons.append("year_chi2_na")
        elif p < YEAR_CHI2_P and status == STATUS_KEEP:
            status, reasons = STATUS_EXCLUDE, reasons + ["year_chi2_p<0.01"]
        rows.append({"market": str(r["market"]) if r is not None else "", "N": int(N), "events_per_year": epy,
                     "swing_atr_pre_med": size, "year_chi2_p": p, "status": status,
                     "survives": status == STATUS_KEEP, "reasons": ";".join(reasons) or "none"})
    return pd.DataFrame(rows)


def stop_check(summary, verdicts, rows, *, market, ladder=LADDER) -> dict:
    """STOP triggers 1-5; a majority is ``len(ladder)//2 + 1`` (6 of 10) ladder windows.

    Trigger 2's numerator is the windows that survive the two event-count drops and then fail
    the year test (``status == 'exclude'``); single-window failures never STOP. The result is
    always produced, with an explicit ``"none fired"`` summary.
    """
    need = len(ladder) // 2 + 1
    v = verdicts[verdicts["market"] == market]
    lab = _rows(rows, labelled=True)
    vc = lab["label"].value_counts(normalize=True) if len(lab) else {}
    shares = [float(vc.get(1.0, 0.0)), float(vc.get(-1.0, 0.0)), float(vc.get(0.0, 0.0))]
    year_fail = int((v["status"] == STATUS_EXCLUDE).sum())
    low_events = int((~np.isfinite(v["events_per_year"]) | (v["events_per_year"] < MIN_EVENTS_PER_YEAR)).sum())
    low_size = int((~np.isfinite(v["swing_atr_pre_med"]) | (v["swing_atr_pre_med"] < MIN_PRE_FILTER_ATR)).sum())
    survivors = int(v["survives"].sum())
    triggers = {"1_class_share_above_80pct": bool(len(lab) and max(shares) > CLASS_SHARE_MAX),
                "2_majority_survivors_fail_year_test": bool(year_fail >= need),
                "3_majority_windows_below_30_events_per_year": bool(low_events >= need),
                "4_majority_windows_pre_filter_median_below_0.5atr": bool(low_size >= need),
                "5_zero_windows_survive": bool(survivors == 0)}
    fired = [k for k, hit in triggers.items() if hit]
    return {"market": market, "n_windows": int(len(v)), "majority_threshold": need, "triggers": triggers,
            "fired": fired, "verdict": "STOP" if fired else "CONTINUE",
            "stop_summary": "; ".join(fired) if fired else "none fired",
            "counts": {"surviving": survivors, "year_test_fail": year_fail, "below_30_events_per_year": low_events,
                       "pre_filter_median_below_0.5atr": low_size, "class_n": int(len(lab)),
                       "max_class_share": max(shares) if len(lab) else np.nan}}


def _append_ledger(ledger_path, verdicts, market, span_years, vertical, universe) -> None:
    """One row per evaluated window, failures included (a re-run replaces its row)."""
    ledger = TrialsLedger(ledger_path)
    for _, r in verdicts.iterrows():
        epy = r["events_per_year"]
        status = {"keep": "OK", STATUS_EXCLUDE: "EXCLUDE", STATUS_DIAGNOSTIC: "DIAGNOSTIC"}[r["status"]]
        row = {"stage": "A-census", "config_id": f"A-census:{market}:N{int(r['N'])}:v{vertical}",
               "status": "FAIL" if not np.isfinite(epy) or epy <= 0 else status,
               "metric_name": "events_per_year", "metric_value": float(epy) if np.isfinite(epy) else 0.0,
               "note": f"verdict={r['status']}; reasons={r['reasons']}; universe={universe}; span_years={span_years:.3f}"}
        try:
            ledger.append(row)
        except ValueError:  # already evaluated -> keep exactly one row per window
            ledger.append(row, overwrite=True)


def list_symbols(market, *, limit=None, raw_root=None) -> list[str]:
    """Sorted raw symbols available for ``market`` (``limit`` caps the count)."""
    root = Path(raw_root) if raw_root else Path(RAW_ROOT) / f"market={market}"
    names = sorted(p.name[len("symbol="):-len(".parquet")]
                   for p in root.glob("symbol=*.parquet") if p.is_file())
    return names[:limit] if limit else names


def run_census(market, symbols, out_dir, *, ladder=LADDER, vertical=PRIMARY_VERTICAL, reader=None,
               ledger_path=None, sector_map=None, smoke=False, cutoff=CUTOFF) -> dict:
    """Evaluate every ladder window for one market; write window_summary.csv, drop_verdicts.csv
    and stop_check.json under ``out_dir``.

    Symbol-sequential: one symbol frame is in memory at a time and only event-level rows are
    pooled. The ledger defaults to ``<out_dir>/ledger.csv`` for a smoke run (never the frozen
    repo ledger) and to ``reports/fractal_val/ledger.csv`` for the full-universe run.
    """
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    ledger = Path(ledger_path) if ledger_path else (out_dir / "ledger.csv" if smoke else LEDGER_PATH)
    if sector_map is None:
        sm = pd.read_csv(SECTOR_MAP_PATH)
        sector_map = dict(zip(sm["symbol"].astype(str), sm["sector"].astype(str)))
    read = reader or (lambda s: read_raw(Path(RAW_ROOT) / f"market={market}" / f"symbol={s}.parquet"))
    per_window, first, last = {N: [] for N in ladder}, {}, {}
    for sym in symbols:
        try:
            df = read(sym)
        except FileNotFoundError:
            continue
        if df is None or len(df) == 0:
            continue
        df = df.sort_values("date", kind="mergesort").reset_index(drop=True)
        stamp = pd.to_datetime(df["date"])
        first[sym], last[sym] = stamp.iloc[0], stamp.iloc[-1]
        sector = str(sector_map.get(sym, "unmapped"))
        for N in ladder:
            if len(df) >= 2 * N + 1 + vertical:  # 2N+1 swing bars plus label room
                per_window[N].append(collect_events(df, N, vertical=vertical, sector=sector, cutoff=cutoff))
    frames = [f for N in ladder for f in per_window[N]]
    rows = pd.concat(frames, ignore_index=True) if frames else pd.DataFrame(columns=EVENT_ROW_COLUMNS)
    if len(rows):
        rows["pre_filter"] = rows["pre_filter"].astype(bool)
    span_years = ((max(last.values()) - min(first.values())).days / 365.25) if last else 0.0
    summary = window_summary(rows, market=market, span_years=span_years, ladder=ladder, vertical=vertical)
    verdicts = drop_verdicts(summary, ladder=ladder)
    stop = stop_check(summary, verdicts, rows, market=market, ladder=ladder)
    summary.to_csv(out_dir / "window_summary.csv", index=False)
    verdicts.to_csv(out_dir / "drop_verdicts.csv", index=False)
    (out_dir / "stop_check.json").write_text(json.dumps(stop, indent=2))
    _append_ledger(ledger, verdicts, market, span_years, vertical, "smoke" if smoke else "full")
    return {"market": market, "symbols": list(symbols), "span_years": span_years, "rows": rows,
            "summary": summary, "verdicts": verdicts, "stop": stop, "out_dir": str(out_dir),
            "ledger": str(ledger)}
