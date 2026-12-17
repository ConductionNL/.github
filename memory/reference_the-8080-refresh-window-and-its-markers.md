---
name: the-8080-refresh-window-and-its-markers
description: "The :8080 refresh window (EXSET-LAND/window.sh pull/data/health) puts Nextcloud into maintenance during repair, writes partial REFRESH markers, and must never run while measurement lanes run."
metadata:
  type: reference
  node_type: memory
  hub: dev-environment
  harvested_from: e7f5038b-4a0d-433d-b9dd-e4a887517d1d.md
  harvest_run: 2026-11-23-0900
  visibility: public
---

Script: ~/memcap-work/screens/round6/R20/EXSET-LAND/window.sh with phases pull / data / health; each run writes REFRESH-<n> plus run-<n>-<phase>.out.
- The data phase runs a repair, which puts :8080 in maintenance (503 for everyone). On 28 Oct 2026 an extra data pass started after measurement lanes had begun and invalidated every board measured from 08:04. Hold any data pass or app upgrade (e.g. filinq) until all measurement runs finish.
- A window that stops (low disk) can leave a PARTIAL marker; on 29 Oct lanes started measuring a half-updated :8080 on it. Waiters must require the marker's "## Health" section AND maintenance false, not the file's existence.
- OpenRegister's nightly example-set refresh job (ExampleSetDailyRefreshJob) held the data lock about an hour on 28 Oct and the set install was refused; window.sh now waits for it, capped at 40 min.
- Speed-ups of 28 Oct (WINDOW-PERF): repair only when the `repair-needed` or `force-repair` flag file exists, DB password read once, skip builds when no frontend file changed, `@@` step timestamps. With shillinq #2119 (re-save once per version) and openregister #5004 (skip unchanged objects) a window went from about 59 to about 10 minutes.
- The window stops itself under about 5 GB free (data phase under 3 GB) to protect the database; pause heavy lane check runs while its data phase runs.
- The REFRESH-<w> marker appears after the pull phase; wait for its `## Health` section (2 Nov, window 9c: a watch started a re-measure 30 minutes early). Do not merge an app version bump while a window pulls (it triggers an upgrade mid-window); a window that crashed with Docker leaves the example-set install lock held.
- ExampleSetDailyRefreshJob is started by cron right after a maintenance:repair and holds the set lock 5 to 21 minutes (once about an hour); an install meanwhile is refused with "another install or removal of set is running".
- `EXSET-LAND/hold/<mount>` keeps an app at its commit; `EXSET-LAND/ncv-override.tgz` (symlink to a packed nc-vue branch build) makes the dossiq build swap that tarball into node_modules without touching package.json; delete the symlink once the npm release exists. pipelinq re-imports via `POST /apps/pipelinq/api/settings/reimport`, dossiq and portaliq via `/api/settings/load`.

Related: [[fix-deploy-then-measure-rounds]] [[concurrent-goal-sessions-share-one-instance]] [[after-a-wsl-restart-custom-apps-mount-empty-and-status-reads-healthy]] [[screens-board-look-round6]] [[occ-upgrade-refetches-the-app-and-deletes-src]] [[live-slice-memory-cap-kills-big-webpack-builds]] [[8080-is-an-example-environment]] [[openregister-example-set-loader]] [[a-version-move-on-the-mounted-checkout-takes-8080-down]]
