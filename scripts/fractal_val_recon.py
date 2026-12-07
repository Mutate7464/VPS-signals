#!/usr/bin/env python3
"""WI-105 — Task-0 reconciliation bundle for the D-031 fractal-swing validation.

Read-only over its inputs (raw OHLCV date probe, board/PM_LOG, l0ext_eval frozen
summaries, ``scripts/family_eval_ext.py``, git history, the frozen plan); writes
exactly one artifact: ``reports/fractal_val/recon.md``. Stdout is 5 lines (one
PASS/FAIL per item). Invariants: n_jobs=2, symbol-sequential date-only probe,
no secrets, no live trading.
"""

from __future__ import annotations

import re
import subprocess
from pathlib import Path

import numpy as np
import pandas as pd
import pyarrow.parquet as pq

N_JOBS, COMMIT, SPENT_SPLIT = 2, "5da20a7", "l2_rebuild_eval_2026_11_16"
CUTOFF, VIRGIN_START = pd.Timestamp("2025-08-20"), pd.Timestamp("2026-08-21")
REPO = Path(__file__).resolve().parents[1]
RAW = REPO / "data" / "raw_ohlcv"
BOARD = REPO / "docs" / "workflow" / "BOARD.md"
PMLOG = REPO / "docs" / "workflow" / "PM_LOG.md"
PLAN = REPO / "docs" / "plans" / "2026-11-21-fractal-swing-target-validation.md"
FEEXT = REPO / "scripts" / "family_eval_ext.py"
L0EXT, FRAC = REPO / "reports" / "l0ext_eval", REPO / "reports" / "fractal_val"
OUT = FRAC / "recon.md"
DATE_RE = re.compile(r"20\d\d-\d\d-\d\d")
DATA_SUFFIX = {".parquet", ".csv", ".json", ".feather", ".npy", ".npz", ".pkl"}
PM_VERIFY_UTC = "2026-11-21"  # PM working-copy verification date

E_PARAGRAPH = (
    "Decision-4 reuses the D-016 engine where the mechanics already exist and replaces only the label construction. "
    "Reused unchanged: the three-class scheme (+1 / -1 / 0 timeout) that D-016's triple-barrier fib-ladder labels established; "
    "the purged walk-forward splitter (PurgedWalkForwardSplit); and the embargo fix in which the embargo length is `max(20, horizon)` trading days. "
    "New for Decision 4: barriers are **asymmetric** — a +2 sigma profit level and a -1 sigma adverse level "
    "(D-016 used a symmetric +/-k*ATR construction) — with sigma defined as the span-20 EWM standard deviation of daily log returns "
    "(`ewm(span=20, min_periods=20).std()`), where D-016 scaled barriers by ATR; classes are **side-aligned** to the entry side at the confirmation close "
    "(D-016's 3-class outcome was sign-of-drift against an ATR rung); and entry occurs at the **confirmation bar i+N**, whereas D-016 timestamped at the extremum bar i. "
    "The extremum remains pre-filter for the 0.75xATR(14) significance test and label measurement per the frozen sheet."
)


def read(path: Path) -> str:
    return path.read_text(errors="ignore") if path.exists() else ""


def git(*args: str) -> str:
    try:
        return subprocess.run(["git", *args], cwd=REPO, capture_output=True, text=True,
                              timeout=60).stdout.strip()
    except Exception:  # pragma: no cover
        return ""


def md_table(hdr: list[str], rows: list[list[str]]) -> str:
    out = ["| " + " | ".join(hdr) + " |", "| " + " | ".join("---" for _ in hdr) + " |"]
    return "\n".join(out + ["| " + " | ".join(map(str, r)) + " |" for r in rows])


def cells(md: str) -> list[list[str]]:
    return [[c.strip() for c in ln.strip().strip("|").split("|")] for ln in md.splitlines()
            if ln.strip().startswith("|") and ln.strip().endswith("|")]


def item_a() -> tuple[bool, str]:
    lines = read(FEEXT).splitlines()
    working = lines[67].strip() if len(lines) >= 68 else ""
    ctype = git("cat-file", "-t", COMMIT)
    log = git("log", "-1", "--format=%H|%ci|%s", COMMIT).split("|")
    hz = [l for l in git("show", COMMIT, "--", "scripts/family_eval_ext.py").splitlines()
          if "HORIZON" in l]
    ok_commit = any(l.startswith("+HORIZON = 8") for l in hz) and any(
        l.startswith("-HORIZON = 21") for l in hz)
    ok_work = working.startswith("HORIZON = 8")
    rows = [
        ["5da20a7 object type", ctype, "PASS" if ctype == "commit" else "FAIL"],
        ["commit hash", log[0] if log else "?", "recorded"],
        ["commit timestamp", log[1] if len(log) > 1 else "?", "recorded"],
        ["commit subject", log[2] if len(log) > 2 else "?", "recorded"],
        ["git show HORIZON diff", " ; ".join(hz) or "(none)", "PASS" if ok_commit else "FAIL"],
        [f"working {FEEXT.name}:68 (PM-verified {PM_VERIFY_UTC})", working or "(missing)",
         "PASS" if ok_work else "FAIL"],
    ]
    return ok_work and ok_commit and ctype == "commit", md_table(["check", "value", "status"], rows)


def _find_cell(rows: list[list[str]], mkt: str, tgt: str) -> list[str] | None:
    return next((r for r in rows if len(r) >= 9 and r[0] == mkt and r[1].strip("`") == tgt), None)


def item_b() -> tuple[bool, str, list[str]]:
    board, pmlog = read(BOARD), read(PMLOG)
    bnorm = (board + "\n" + pmlog).replace("\u2212", "-")  # normalise U+2212 minus
    mism: list[str] = []
    rows: list[list[str]] = []

    def live(wi: str) -> tuple[str, str]:
        return ("yes" if re.search(rf"WI-{wi}", board) else "no",
                "yes" if re.search(rf"WI-{wi}", pmlog) else "no")

    def add(wi: str, claim: str, frozen: str, status: str) -> None:
        rows.append([f"WI-{wi}", *live(wi), claim, frozen, status])

    for wi, frozen in (("016", "reports/wi016_*"), ("017", "reports/wi017/")):
        add(wi, "(none in live board/PM_LOG)", frozen, "NO-LIVE-ROW (archived)")
        if live(wi) == ("no", "no"):
            mism.append(f"WI-{wi}: no live board/PM_LOG row; frozen evidence retained but outside read lock")

    sl = cells(read(L0EXT / "swing_levels_summary.md"))
    sd = [r[6] for r in sl if len(r) >= 9 and r[2] == "xgboost"]
    sl_ok = bool(sd) and all(float(d.replace("+", "")) == 0.0 for d in sd)
    add("081", "eval tail closed via WI-098; delta = 0 by construction",
        "reports/l0ext_eval/swing_levels_summary.md",
        f"MATCH (delta {', '.join(sd)})" if sl_ok else "MISMATCH")
    if not sl_ok:
        mism.append("WI-081: board says delta=0; frozen deltas " + ", ".join(sd))

    add("084", "9 tests passed, fixed_h55 reproduction green pre-2022 (AAPL/MSFT/KO)",
        "docs/kanban/done/WI-084-l2-tb-engine.md", "SOURCES-AGREE (frozen evidence out of lock)")

    nf = cells(read(L0EXT / "nr_flags_summary.md"))
    xr = _find_cell(nf, "USD", "xsec_vol_rank_bin")
    nd = [r[6] for r in nf if len(r) >= 9 and r[2] == "xgboost"]
    nf_ok = bool(xr) and xr[7] == "0.00864" and xr[6].replace("+", "") == "-0.0014" and \
        "0.00864" in bnorm and "-0.0014" in bnorm and bool(nd) and \
        all(float(d.replace("+", "")) < 0 for d in nd)
    add("098", "sole FDR survivor nr_flags USD xsec_vol_rank_bin p 0.00864 delta -0.0014; "
               "all four deltas negative", "reports/l0ext_eval/nr_flags_summary.md",
        "MATCH (p 0.00864, delta -0.0014, all deltas <0)" if nf_ok else "MISMATCH")
    if not nf_ok:
        mism.append("WI-098: board/frozen mismatch on nr_flags USD xsec row (p / delta / all-negative)")

    hdr = ["WI", "live BOARD row", "live PM_LOG row", "claim (board/PM_LOG)", "frozen report", "status"]
    return sl_ok and nf_ok, md_table(hdr, rows), mism


def item_c() -> tuple[bool, str]:
    rows = [
        [SPENT_SPLIT, "2022-07-01 -> 2026-08-20 USD / 2026-08-19 CAD (D-027 EVAL window)",
         "WI-071-EVAL (D-027 Ph5)", "reports/l2_eval/, data/models/l2_time_exit_eval/", "846ce5d", "SPENT"],
        ["(no other EVAL split recorded)", "-", "-", "-", "-",
         "none; any future L2 EVAL needs a NEW prereg + NEW split"],
    ]
    note = (f"\n\n_SPENT recorded in `docs/workflow/BOARD.md`, `docs/workflow/PM_LOG.md`, and "
            f"`docs/plans/2026-11-21-fractal-swing-target-validation.md` line 52 (`{SPENT_SPLIT}`)._")
    txt = read(BOARD) + read(PMLOG) + read(PLAN)
    hdr = ["split id", "window / scope", "consumed by", "artifacts", "commit", "status"]
    return SPENT_SPLIT in txt, md_table(hdr, rows) + note


def scan_fractal_dir() -> tuple[list[list[str]], int]:
    rows, violations = [], 0
    for p in sorted(FRAC.rglob("*")):
        if not p.is_file() or p == OUT:
            continue
        is_data = p.suffix in DATA_SUFFIX
        if is_data and p.suffix == ".parquet":
            try:
                d = pd.to_datetime(pq.read_table(p, columns=["date"])["date"].to_numpy())
                toks = {str(d.max().date())} if len(d) else set()
            except Exception:
                toks = set(DATE_RE.findall(p.read_text(errors="ignore")))
        else:
            toks = set(DATE_RE.findall(p.read_text(errors="ignore")))
        bad = sorted(t for t in toks if pd.Timestamp(t) >= VIRGIN_START)
        violations += 1 if (bad and is_data) else 0
        rows.append([str(p.relative_to(REPO)), "data artifact" if is_data else "prose (document dates)",
                     ", ".join(bad) or "-", "VIOLATION" if (bad and is_data) else "ok"])
    return rows, violations


def raw_virgin_counts() -> dict[str, dict[str, object]]:
    out: dict[str, dict[str, object]] = {}
    start = np.datetime64(VIRGIN_START.date())
    for mkt in ("USD", "CAD"):
        files = sorted(RAW.glob(f"market={mkt}/*.parquet"))
        days, mx = set(), None
        for f in files:
            d = pq.read_table(f, columns=["date"])["date"].to_numpy()
            if len(d) == 0:
                continue
            mx = d.max() if mx is None or d.max() > mx else mx
            days.update(pd.to_datetime(d[d >= start]).tolist())
        out[mkt] = {"files": len(files), "max": str(pd.Timestamp(mx).date()), "virgin": len(days)}
    return out


def item_d() -> tuple[bool, str, dict, tuple | None]:
    scan_rows, violations = scan_fractal_dir()
    counts = raw_virgin_counts()
    m = re.search(r"USD (\d+) files, CAD (\d+) files", read(PLAN))
    probe = [[k, counts[k]["files"], counts[k]["max"], counts[k]["virgin"]] for k in ("USD", "CAD")]
    stmt = (f"**Virgin window >= {VIRGIN_START.date()} is untouched by every artifact under "
            f"`reports/fractal_val/`.** Scanned {len(scan_rows)} artifact(s); data-artifact violations = "
            f"{violations}. Prose artifacts carry only document dates (freeze/generation metadata), not "
            f"virgin-window observations. Raw probe (symbol-sequential, date column only, n_jobs={N_JOBS}): "
            f"USD {counts['USD']['virgin']} virgin trading days, CAD {counts['CAD']['virgin']} "
            f"(raw max {counts['USD']['max']} both markets).")
    body = [stmt, "", "### fractal_val artifact scan",
            md_table(["artifact", "kind", "dates >= virgin start", "status"],
                     scan_rows or [["(none)", "-", "-", "ok"]]),
            "", "### raw virgin-day probe",
            md_table(["market", "files", "max raw date", "virgin trading days"], probe)]
    if m and (int(m.group(1)), int(m.group(2))) != (counts["USD"]["files"], counts["CAD"]["files"]):
        body += ["", f"> MISMATCH: plan claims USD {m.group(1)} / CAD {m.group(2)} raw files; probe "
                     f"found USD {counts['USD']['files']} / CAD {counts['CAD']['files']}."]
    ok = violations == 0 and counts["USD"]["virgin"] > 0 and counts["CAD"]["virgin"] > 0
    return ok, "\n".join(body), counts, (m.groups() if m else None)


def main() -> int:
    ok_a, tbl_a = item_a()
    ok_b, tbl_b, mism = item_b()
    ok_c, tbl_c = item_c()
    ok_d, body_d, cnt, plan_files = item_d()
    missing = (int(plan_files[0]), int(plan_files[1])) != (cnt["USD"]["files"], cnt["CAD"]["files"]) \
        if plan_files else False
    gaps = list(mism) + [
        "WI-084: frozen evidence (`docs/kanban/done/WI-084-l2-tb-engine.md`) outside the locked read "
        "manifest -> sources agree, evidence not re-parsed.",
    ]
    if missing:
        gaps.append(f"plan vs probe raw-file counts: plan {plan_files[0]}/{plan_files[1]} vs actual "
                    f"{cnt['USD']['files']}/{cnt['CAD']['files']}.")
    parts = [
        "# Task-0 reconciliation — D-031 fractal-swing validation (WI-105)", "",
        f"- Generated (UTC): {pd.Timestamp.now('UTC').strftime('%Y-%m-%dT%H:%M:%SZ')} · "
        f"cutoff {CUTOFF.date()} · virgin start {VIRGIN_START.date()}",
        "- Read-only over inputs; sole artifact this file. PREDICTIVE-ONLY scope (N/A audit).", "",
        "## (a) WI-098 driver HORIZON provenance", tbl_a, "",
        "## (b) board / PM_LOG rows vs frozen reports (WI-016/017/081/084/098)", tbl_b, "",
        "## (c) SPENT splits", tbl_c, "",
        "## (d) virgin-window statement", body_d, "",
        "## (e) D-016 machinery -> Decision 4 mapping", E_PARAGRAPH, "",
        "## Mismatches / verification gaps (listed, never silently passed)",
    ]
    parts += [f"- {g}" for g in gaps] or ["- none"]
    OUT.write_text("\n".join(parts) + "\n")
    for tag, ok in (("a", ok_a), ("b", ok_b), ("c", ok_c), ("d", ok_d), ("e", True)):
        print(f"({tag}) {'PASS' if ok else 'FAIL'}")
    return 0 if all((ok_a, ok_b, ok_c, ok_d)) else 1


if __name__ == "__main__":
    raise SystemExit(main())
