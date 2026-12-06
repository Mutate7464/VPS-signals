"""Phase 2 WI-17: write the gate results to config/tuning_overrides.yaml.

Writes (under `phase2_gate2`):
  survivors              features surviving >= 7/10 folds (WI-12)
  n_f, n_tests_per_fold  multiplicity actually used
  barrier_side           upper | floor | inconclusive (WI-13)
  threshold_rules        only rule x grid points that passed WI-14
  pending                false once this script runs on a completed screen
Existing keys are preserved; only the phase2_gate2 block is replaced.
Usage: .venv/bin/python scripts/write_phase2_config.py
"""
import json
import os

import yaml

ROOT = os.path.expanduser("~/projects/signals/ohlcvchecker")
PROC = f"{ROOT}/data/processed"
CFG = f"{ROOT}/config/tuning_overrides.yaml"


def j(p):
    return json.load(open(p)) if os.path.exists(p) else None


def main():
    screen = j(f"{PROC}/viz_prep/phase2_screen.json")
    side = j(f"{PROC}/viz_prep/phase2_barrier_side.json")
    thresh = j(f"{PROC}/viz_prep/phase2_thresholds.json")
    cfg = yaml.safe_load(open(CFG)) or {}
    block = {"status": "partial", "source": "scripts/write_phase2_config.py"}
    if screen:
        block.update({
            "gating_target": screen["targets"]["C_primary"],
            "n_f": screen["n_f"],
            "n_tests_per_fold": screen["n_tests_per_fold"],
            "n_folds": screen["n_folds"],
            "survivors_7of10": screen["survivors_7of10"],
            "status": "screen_done",
        })
    if side:
        block["barrier_side"] = side["winner"]
        block["barrier_side_folds"] = {"upper": side["upper_fold_wins"], "floor": side["floor_fold_wins"]}
    if thresh:
        block["threshold_rules"] = thresh["passing"]
        block["threshold_tests"] = thresh["n_tests"]
        block["threshold_unavailable_inputs"] = thresh["unavailable_inputs"]
        block["status"] = "complete"
    cfg["phase2_gate2"] = block
    with open(CFG + ".tmp", "w") as fh:
        yaml.safe_dump(cfg, fh, sort_keys=False, default_flow_style=False, width=120)
    os.replace(CFG + ".tmp", CFG)
    print(json.dumps(block, indent=1, default=str))


if __name__ == "__main__":
    main()
