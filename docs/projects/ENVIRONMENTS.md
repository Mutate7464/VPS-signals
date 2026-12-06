# ENVIRONMENTS — Python venvs, what they are for, how to rebuild

Recorded 2026-12-06 before deleting the OHLCV venv. Both venvs use CPython 3.14 managed by uv (0.13.x).

## 1. signals (`signals/.venv`)

- **Source of truth:** `pyproject.toml` + `uv.lock` (lock checked with `uv lock --check` on 2026-12-06: consistent, 84 packages resolved; 76 installed).
- **Rebuild:** `cd ~/projects/signals && uv sync`
- **Direct dependencies (pyproject):** numpy, pandas, pyarrow, pyyaml, psutil, pytest, scikit-learn, statsmodels, xgboost-cpu, matplotlib, ib_async, pandas_market_calendars, torch, lightgbm, catboost, dash, plotly, gunicorn.
- **Used by:** the daily screener (`scripts/wi014_screener.py`), research scripts, tests, IBKR ingest (`ib_async`), and the visualizer dashboard (`gunicorn src.visualizer.app:server`, port 8050).
- **Status 2026-12-06:** `.venv` removed. The visualizer (gunicorn on 127.0.0.1:8050) was stopped first; it is not running. To restart: `uv sync`, then `uv run gunicorn --workers 1 --threads 2 --bind 127.0.0.1:8050 --timeout 120 --access-logfile - src.visualizer.app:server`.

## 2. OHLCVchecker (`signals/ohlcvchecker/.venv`) — removed 2026-12-06

- **Source of truth:** none. The repo has no `pyproject.toml` or `uv.lock`. The exact versions below were captured from the installed venv (43 packages) before deletion. This list is the only record.
- **Rebuild (approximate, verify with tests):**
  ```
  cd ~/projects/signals/ohlcvchecker
  uv venv --python 3.14 .venv
  uv pip install --python .venv/bin/python numpy pandas pyarrow pyyaml scipy scikit-learn plotly lightgbm xgboost catboost matplotlib pytest tabulate
  ```
  Then run `uv run pytest` or `.venv/bin/python -m pytest` to check the environment.
- **Direct imports found in code** (grep of `src/`, `scripts/`, `tests/`): numpy, pandas, pyarrow, yaml, plotly (21 files), scipy (8), scikit-learn (7), lightgbm (4), xgboost (1), catboost (only in phase-3 suite scripts). Also pytest.
- **Included without import check:** matplotlib and tabulate (kept for safety; the grep did not confirm they are used).
- **Not imported by OHLCV code:** torch, statsmodels, duckdb, graphviz. Do not install them unless a new script needs them.
- **Used by:** phase 0–3 pipeline (`src/phase*.py`), P2-ML track (`scripts/p2ml_*`), tests. The report server (`ohlcv-reports.service`) uses system Python and does not need this venv.
- **Torch note:** the old venv had `torch==2.15.0+cpu`. The CPU build comes from the PyTorch CPU index, not PyPI. Only needed if a torch script is added.

## 3. Appendix — OHLCV venv as installed on 2026-12-06 (exact pins)

```
catboost==1.2.10
cloudpickle==3.1.3
contourpy==1.4.0
cycler==0.12.1
duckdb==2.0.1
filelock==4.2.4
fonttools==4.69.1
fsspec==2026.9.0
graphviz==0.21
iniconfig==2.3.1
jinja2==3.1.6
joblib==1.6.0
kiwisolver==1.5.1
lightgbm==4.7.0
markupsafe==3.0.3
matplotlib==3.11.2
mpmath==1.3.0
narwhals==2.29.0
networkx==3.7
numpy==2.5.5
nvidia-nccl-cu13==2.32.6
packaging==26.3
pandas==3.1.1
pillow==13.0.0
plotly==7.1.0
pluggy==1.7.0
pyarrow==26.0.1
pygments==2.21.0
pyparsing==3.3.3
pytest==9.2.0
python-dateutil==4.0.0
pyyaml==6.0.4
scikit-learn==1.9.1
scipy==1.18.1
setuptools==78.1.0
six==1.17.0
sympy==1.14.0
tabulate==0.10.0
threadpoolctl==3.8.0
torch==2.15.0+cpu
typing-extensions==4.16.0
tzdata==2026.6
xgboost==3.4.1
```
