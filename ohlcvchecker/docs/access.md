# Accessing reports/viz from your M1 Mac

Reports are served read-only over `127.0.0.1:8811` on the VPS
(`python3 -m http.server 8811 --bind 127.0.0.1` from `reports/`, logs at
`logs/reports_server.log`, managed as a persisted Hermes background process).
Reach it through an SSH tunnel — same pattern as the signals visualizer (8050):

```bash
# from the Mac:
ssh -N -L 8811:127.0.0.1:8811 <vps>     # <vps> = your existing ssh alias for this KVM
open http://localhost:8811/index.html
```

URLs (after the tunnel is up):
- Index: http://localhost:8811/index.html
- Phase 1 target EDA dashboard: http://localhost:8811/viz/phase_1_target_eda.html
- Phase 1 candlestick extrema: http://localhost:8811/viz/phase_1_candles_extrema.html
- Phase 0/2: /viz/phase_0_data_audit.html, /viz/phase_2_features_regimes.html

Notes:
- plotly.js loads from CDN — the tunnel must stay open while viewing.
- Restart the server if the VPS reboots: `cd ~/projects/signals/ohlcvchecker/reports &&
  python3 -m http.server 8811 --bind 127.0.0.1 &` (or ask Hermes).
- **Always redirect the server's stdout/stderr to a real file**
  (`>> logs/reports_server.log 2>&1`). If it is launched under a manager whose
  stdout pipe later closes, the process wedges: it still LISTENs and accepts
  TCP, but drops every request with no response (curl shows `000`,
  `RemoteDisconnected`). Symptom check from the VPS: `curl -s -o /dev/null -w
  "%{http_code}" http://127.0.0.1:8811/index.html` — if that fails while `ss -ltn`
  shows the port listening, kill the pid and relaunch with the log redirect.
- Bound to loopback only; nothing is exposed publicly. The VPS address is
  deliberately not recorded in this repo.
