---
name: compdiff-health-gate-assumes-a-complete-window-and-a-browser
description: "COMPDIFF/env.sh gates every board on a health check that needs procest HEAD to equal its build stamp, so a partial refresh window holds each board for 30 minutes or fails it; and COMPDIFF/pw-browsers can be empty."
metadata:
  type: reference
  node_type: memory
  hub: hub_build-deps-e2e
  harvested_from: e7f5038b-4a0d-433d-b9dd-e4a887517d1d.md
  harvest_run: 2026-11-23-0900
  visibility: public
---

28 to 29 Oct 2026, pl4 and r35 measurement lanes started on REFRESH-8m, which was only a partial window (stopped in pull on low disk; procest upgraded but not built, `repair-needed` set).
- `env.sh` sets COMPDIFF_HEALTH to LIVE-Dq/tools/health.sh (procest HEAD must equal its build stamp) and COMPDIFF_STAMP_FILE to dossiq's stamp. On a partial window that holds every board for 30 minutes. Pipelinq-only lanes used `unset COMPDIFF_STAMP_FILE` plus `COMPDIFF_HEALTH='curl -s -m 10 http://localhost:8080/status.php | grep -q "\"maintenance\":false"'`, or a gate comparing the pipelinq mount HEAD with `EXSET-LAND/stamps/pipelinq`.
- A first launch without COMPDIFF_USER/COMPDIFF_PASSWORD fails every board with "no account"; always `source COMPDIFF/env.sh`.
- `COMPDIFF/pw-browsers` was empty (the expected `chromium_headless_shell-1243` was gone), so lanes that load env.sh cannot start a browser; read-only probes used `/opt/google/chrome/chrome`.
- A run that hits maintenance (503, login timeout on `#user`) is invalid: move it aside (`m/<run>-invalid-<hhmm>/`) and do not count it as the lane's one run.
**How to apply:** start measuring only when REFRESH-<n> has its "## Health" section and status.php says maintenance false; check the browser folder first.

Related: [[compdiff-runs-feed-the-screens-stats-page]]
