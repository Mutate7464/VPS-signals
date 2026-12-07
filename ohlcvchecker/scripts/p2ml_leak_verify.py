#!/usr/bin/env python3
"""P2-ML RUN-2 leak verification (split-level) + control + tb_bin diagnostics.

Checks (all against the artifacts the p2ml run actually used):
  1. Split integrity: for every (market, fold, H) the purged/embargoed train/val/test
     positional sets are disjoint AND every train label-end t1 < val start, every val
     t1 < test start (the event-based purge that closes the gappy-ticker leak).
  2. Purge/embargo bar gaps between train->val and val->test.
  3. Controls in the JSONLs: label-copy mutant IC (~1) and shuffled-label |IC| (~0).
  4. xgb_tb_bin diagnostics: val/test AUC + PR-AUC + base rate (is the lift real or a tail artefact).
  5. Universe survivorship: last-bar date per symbol.
Writes reports/p2ml_leak_verify_<date>.json and prints a summary.
"""
from __future__ import annotations
import glob, json, os, sys, time
from pathlib import Path

import numpy as np, pandas as pd, pyarrow.compute as pc, pyarrow.parquet as pq

ROOT = Path(os.path.expanduser("~/projects/signals/ohlcvchecker"))
sys.path.insert(0, str(ROOT / "src"))
import phase3_loader as L  # noqa: E402

FEAT = ROOT / "data/processed/features.parquet"
TDIR = ROOT / "data/processed/interim/p2ml/targets"
FOLDS = [2017, 2018, 2019, 2020, 2021, 2022, 2023, 2024, 2025, 2026]
HS = [70, 120]
MARKETS = ["USD", "CAD"]
JSONLS = {
    "tune": ROOT / "reports/p2ml_tune_2026_12_03.jsonl",
    "wf_usd": ROOT / "reports/p2ml_wf_usd_2026_12_04.jsonl",
    "wf_cad": ROOT / "reports/p2ml_wf_cad_2026_12_04.jsonl",
    "ext_usd": ROOT / "reports/p2ml_ext_usd_2026_12_04.jsonl",
    "ext_cad": ROOT / "reports/p2ml_ext_cad_2026_12_04.jsonl",
}


def market_keys(mkt: str) -> pd.DataFrame:
    """Key columns for one market, features.parquet order, quarantine-excluded (same as the run)."""
    pf = pq.ParquetFile(FEAT)
    keys = []
    for g in range(pf.num_row_groups):
        t = pf.read_row_group(g, columns=["market", "ticker", "date"], use_threads=False)
        t = t.filter(pc.equal(t["market"], mkt))
        if t.num_rows:
            keys.append(t.select(["market", "ticker", "date"]).to_pandas())
    K = pd.concat(keys, ignore_index=True)
    K["date"] = pd.to_datetime(K["date"])
    keep = ~L.load_mask(K)
    return K.loc[keep].reset_index(drop=True)


def load_t1(mkt: str, hs) -> pd.DataFrame:
    files = sorted(glob.glob(str(TDIR / f"market={mkt}" / "symbol=*.parquet")))
    cols = [c for c in [f"t1_{h}" for h in hs]]
    parts = []
    for f in files:
        t = pq.read_table(f, columns=["ticker", "date"] + cols).to_pandas()
        parts.append(t)
    tg = pd.concat(parts, ignore_index=True)
    tg["date"] = pd.to_datetime(tg["date"])
    return tg


def check_splits(mkt: str) -> list[dict]:
    K = market_keys(mkt)
    tg = load_t1(mkt, HS)
    D = K.merge(tg, on=["ticker", "date"], how="left", validate="many_to_one")
    assert len(D) == len(K), (len(D), len(K))
    d = D["date"].to_numpy()
    udates = np.sort(D["date"].unique())
    out = []
    for H in HS:
        t1 = pd.to_datetime(D[f"t1_{H}"]).to_numpy()
        for meta, tr, va, te in L.fold_splits(D, purge=H, embargo=H, t1=t1):
            if meta["fold"] not in FOLDS:
                continue
            s_tr, s_va, s_te = set(tr.tolist()), set(va.tolist()), set(te.tolist())
            disjoint = not (s_tr & s_va) and not (s_tr & s_te) and not (s_va & s_te)
            # label-end purge
            tr_d, va_d, te_d = d[tr], d[va], d[te]
            tr_t1, va_t1 = t1[tr], t1[va]
            va_start, te_start = va_d.min(), te_d.min()
            endok = d[tr].max() < va_start and d[va].max() < te_start
            purge_t1 = bool((pd.Series(tr_t1) < va_start).all()) and bool((pd.Series(va_t1) < te_start).all())
            # bar gaps
            gi_tr_va = int(np.searchsorted(udates, va_start)) - int(np.searchsorted(udates, d[tr].max(), side="right")) 
            gi_va_te = int(np.searchsorted(udates, te_start)) - int(np.searchsorted(udates, d[va].max(), side="right"))
            nat = int(pd.isna(pd.Series(pd.to_datetime(D[f"t1_{H}"])).to_numpy()[tr]).sum())
            out.append(dict(market=mkt, fold=meta["fold"], H=H,
                            n_train=len(tr), n_val=len(va), n_test=len(te),
                            disjoint=disjoint, chronological=endok, t1_purge_ok=purge_t1,
                            train_t1_nat=nat, n_dropped_t1=meta["n_dropped_t1"],
                            gap_train_val_bars=gi_tr_va, gap_val_test_bars=gi_va_te,
                            ok=bool(disjoint and endok and purge_t1 and gi_tr_va >= H - 1 and nat == 0)))
    return out


def check_controls() -> dict:
    res = {}
    for name, p in JSONLS.items():
        rows = [json.loads(l) for l in p.read_text().splitlines() if l.strip()]
        ctl = {}
        for fam in ("control_ridge_mutant", "control_ridge_shuffled"):
            v = [r["val"]["mean_daily_ic"] for r in rows if r["family"] == fam]
            if v:
                ctl[fam] = dict(n=len(v), min=round(min(v), 4), max=round(max(v), 4),
                                mean=round(float(np.mean(v)), 4), max_abs=round(max(abs(x) for x in v), 4))
        res[name] = ctl
    return res


def check_tb_bin() -> dict:
    res = {}
    for name in ("ext_usd", "ext_cad"):
        rows = [json.loads(l) for l in JSONLS[name].read_text().splitlines() if l.strip()]
        tb = [r for r in rows if r["family"] == "xgb_tb_bin"]
        vp = [r["val"]["pr_auc"] for r in tb]
        va = [r["val"]["auc"] for r in tb]
        tp = [r["test"]["pr_auc"] for r in tb]
        ta = [r["test"].get("auc", float("nan")) for r in tb]
        tr_rate = [r["test"].get("train_rate", float("nan")) for r in tb]
        te_rate = [r["test"].get("test_rate", float("nan")) for r in tb]
        res[name] = dict(n=len(tb),
                         val_pr_auc=[round(min(vp), 3), round(max(vp), 3)],
                         val_auc=[round(min(va), 3), round(max(va), 3)],
                         test_pr_auc=[round(min(tp), 3), round(max(tp), 3)],
                         test_auc=[round(min(ta), 3), round(max(ta), 3)],
                         train_up_rate=[round(min(tr_rate), 3), round(max(tr_rate), 3)],
                         test_up_rate=[round(min(te_rate), 3), round(max(te_rate), 3)])
    return res


def check_survivorship(n=200) -> dict:
    last = {}
    for mkt in MARKETS:
        files = sorted((ROOT.parent / "signals/data/raw_ohlcv").glob(f"market={mkt}/symbol=*.parquet"))
        seen = []
        for f in files[:n]:
            t = pq.read_table(f, columns=["date"]).to_pandas()
            seen.append(str(pd.to_datetime(t["date"]).max().date()))
        last[mkt] = dict(n=len(seen), max=max(seen), min=min(seen), n_at_max=seen.count(max(seen)))
    return last


def main():
    t0 = time.time()
    rep = {"generated": time.strftime("%Y-%m-%dT%H:%M:%SZ")}
    splits = []
    for mkt in MARKETS:
        splits += check_splits(mkt)
    rep["splits"] = splits
    rep["splits_all_ok"] = all(s["ok"] for s in splits)
    rep["controls"] = check_controls()
    rep["tb_bin"] = check_tb_bin()
    rep["survivorship"] = check_survivorship()
    out = ROOT / "reports" / f"p2ml_leak_verify_{time.strftime('%Y_%m_%d')}.json"
    out.write_text(json.dumps(rep, indent=1, default=float))
    n_ok = sum(s["ok"] for s in splits)
    print(f"SPLITS {n_ok}/{len(splits)} OK (disjoint + chronological + t1 label-end purge + bar gap)")
    for s in splits:
        if not s["ok"]:
            print("  FAIL", s)
    for name, ctl in rep["controls"].items():
        m = ctl.get("control_ridge_mutant", {}); s = ctl.get("control_ridge_shuffled", {})
        print(f"CONTROL {name:8s} mutant IC min {m.get('min')} | shuffled max|IC| {s.get('max_abs')}")
    for name, t in rep["tb_bin"].items():
        print(f"TB_BIN {name}: val pr_auc {t['val_pr_auc']} auc {t['val_auc']} | test pr_auc {t['test_pr_auc']} auc {t['test_auc']} | up-rate tr {t['train_up_rate']} te {t['test_up_rate']}")
    print("SURVIVORSHIP", json.dumps(rep["survivorship"]))
    print(f"wrote {out}  ({time.time()-t0:.0f}s)")


if __name__ == "__main__":
    main()
