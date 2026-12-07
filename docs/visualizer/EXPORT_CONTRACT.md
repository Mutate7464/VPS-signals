# EXPORT_CONTRACT.md — whitelist export from the audit workbench (WI-090)

> Producer: `src/visualizer/export.py` (`build_export`) · consumer check: `verify_export()`
> Output: `state/viz/exports/<name>.parquet` (+ `<name>.manifest.json`) · plan `26-W47` WI-VIZ-05 · design `D-028`
> This export is a **feature slice for a future gate WI**. It carries evidence only; it
> carries no verdict, label, prediction or raw-price column.

## 1. What may leave the workbench

An export has two roles, kept strictly apart:

| Role | Allowed names | Rule |
|---|---|---|
| **Keys** | `date`, `symbol`, `market` | keys **only**; never a value/filter column |
| **Values** | the 89 float32 features in `src/visualizer/schema.py::FEATURE_FLOAT_COLUMNS` | float32, finite, non-empty |

Everything else is refused. In particular:

| Banned | Reason |
|---|---|
| `fwd_*` (e.g. `fwd_atr_ret_15`) | forward return = label input (no-lookahead, DATA_CONTRACT §3) |
| `y_*` (e.g. `y_y_20d_up`, `y_20d_stay`) | touch labels / targets |
| `p_*` (e.g. `p_y_20d_up`) | model predictions of a target (target-derived) |
| `fold_*` (e.g. `fold_y_20d_up`) | fold ids = model-split metadata |
| any name containing `target` / `label` | target/label-derived |
| `close`, `atr`, `state` | raw price / regime state; not whitelisted features |
| any name outside `FEATURE_FLOAT_COLUMNS` | allow-list is closed (`open`, `volume`, `barCount`, … are refused) |

Passing a key name (e.g. `date`) as a **value** column fails; passing a non-key (e.g.
`rsi_14`) as a **key** fails. This is what "date/symbol/market as keys only" enforces.

## 2. Value validation

- **dtype:** every value column must be `float32`. A `float64` (or integer) column raises
  `DtypeError`; the module never upcasts.
- **finiteness:** `±inf` in any value raises `RangeError`. `NaN` is *allowed* (rolling
  features legitimately start with it) and is counted per column in `value_stats`.
- **ranges:** an optional per-column declared `(low, high)` bound is enforced against the
  observed `min`/`max`; a value outside it raises `RangeError`.
- **keys:** `date` must be datetime/timestamp; `symbol`/`market` must be string, dictionary
  or categorical.

## 3. Output layout

```
state/viz/exports/
├── <name>.parquet          # keys + whitelisted float32 value columns, snappy
└── <name>.manifest.json    # provenance sidecar (no verdict field)
```

`<name>` must be a flat file stem. `../`, slashes and empty names raise `ExportError`;
every path is resolved and must stay under the state dir (`state/viz/`). No file outside
`state/viz/` is ever written by the UI process.

### Parquet file metadata (repeated inside the file)

| Key | Value |
|---|---|
| `watermark` | `evidence only - no verdicts; out-of-fold, but threshold-selection bias risk` |
| `export_contract` | `docs/visualizer/EXPORT_CONTRACT.md` |
| `no_verdict` | `true` |
| `wi` | `WI-090` |

### Manifest fields

`wi`, `contract`, `name`, `path`, `market`, `source`, `keys`, `columns`, `n_rows`,
`n_jobs`, `value_ranges`, `value_stats` (per-column `dtype`/`min`/`max`/`n_finite`/
`nan_count`/`inf_count`/`declared_range`), `watermark`, `generated_utc`, `notes`.

## 4. No verdict field (DoD)

`assert_no_verdict_field()` walks the manifest recursively and `verify_export()` walks the
file columns: no key or column may contain `verdict`, `adopt`, `reject`, `recommend` or
`decision`. The export therefore cannot be read as a gate decision.

## 5. Consumer recipe (future gate WI)

```python
from src.visualizer.export import verify_export
import pyarrow.parquet as pq

report = verify_export("state/viz/exports/<name>.parquet")   # raises on any drift
table = pq.read_table("state/viz/exports/<name>.parquet")    # keys + float32 features only
```

`verify_export()` re-checks the column namespaces, the float32 dtypes, the watermark and
the `no_verdict` flag, and returns a summary. A gate WI reads the file read-only; it never
writes back into `state/viz/`.

## 6. Invariants (AGENTS.md / D-028)

- Reads are column-projected pyarrow only; the panel is never re-read by this module (the
  caller supplies a projected frame).
- `data/` is opened read-only; the UI process writes **only** under `state/viz/`.
- `n_jobs=2` (repo cap); this module does no parallel work.
- No `dcc.Interval`, `debug=False`, one gunicorn worker — unchanged by this card.

## 7. Deviations recorded as evidence

1. The card's `write_files` names `docs/kanban/draft/WI-090.md`, but the card is filed and
   locked at `docs/kanban/in_progress/WI-090.md` (`.hermes/locks.json`); no draft duplicate
   was created and the in-progress card is the single source.
2. The frozen schema has **92 feature-panel columns (89 float32 features + 3 keys)**, not
   the plan's assumed 249; the whitelist is the measured `FEATURE_FLOAT_COLUMNS`.
3. `p_*` and `fold_*` are banned as target-derived (the card names `fwd_*`/`y_*` and
   "target-derived cols"); this is the conservative reading of that clause.
