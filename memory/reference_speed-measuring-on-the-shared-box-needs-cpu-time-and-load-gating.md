---
name: speed-measuring-on-the-shared-box-needs-cpu-time-and-load-gating
description: "On the shared local box a wall-clock speed A/B is noise (load 2-63 inflates measureLoad totals 2-5x); measure interleaved, with trace thread time, excimer for server time and a load-gated runner"
metadata:
  type: reference
  node_type: memory
  hub: hub_build-deps-e2e
  visibility: public
---

29 Nov 2026, help-launchpad-local-speed: with 6+ agents on the WSL box the load average swung 2-63 within an hour, and the same Nextcloud Dashboard floor read 640 ms at load 2 and 3250 ms at load 40. A single wall-clock before/after says nothing.

What worked:
- A private sandbox stack (compose `nextcloud:34-apache` + postgres + redis on its own port, the lane's own clone mounted as `custom_apps/<app>`, appstore off, cron mode). Never measure by changing :8076.
- Interleaved variants: prebuild each bundle into `.perf-js-<v>` and point a `js` symlink at it per round.
- Per-load Chromium trace: main-thread thread time (`RunTask` `tdur`), `UpdateLayoutTree` count and the forced ones (with stack) hold up much better than wall totals.
- Server time: `pecl install excimer` in the container + an `auto_prepend_file` that profiles only requests with an `X-Prof: 1` header; compare `PageController::index` samples.
- A load-gated runner (start each page set only below a load threshold); report the load next to every number.

Traps found on the way:
- The setup wizard opens for admin on every launchpad page unless localStorage `cn-setup-wizard-dismissed:launchpad:<manifest setup version>` is set; it inflates the Workspace.
- hydra `diff-check.sh` fetches `origin/development`, so a later `git diff origin/development` is no longer your base: pin the base sha.
- `pgrep -f "<cmd>"` / `pkill` patterns match your own shell; kill by PID.
- An `--admin` merge into nextcloud-vue `main` was refused by the permission check (launchpad `development` was allowed): queue nc-vue merges for the coordinator.
- (30 Nov) Disable `firstrunwizard` in the sandbox (`occ app:disable firstrunwizard`): its "Nextcloud Hub" modal opens on every load for a user who never closed it and forces a whole-page restyle (~950 elements) on both the Workspace and the floor.
- (30 Nov) Restyled-element counts (`UpdateLayoutTree.elementCount`, summed) are a better A/B signal than wall time, but still timing-dependent under load: compare interleaved, and confirm a removed pass in the per-recalc list.
- (30 Nov) cpu.cjs writes `results/<label>.json` per run; with one label per round the second user's run overwrites the first. Parse the log lines instead.

Related: [[pgrep-f-matches-the-shell-that-runs-it]] · [[a-class-change-restyles-the-whole-subtree-on-nextcloud]]
