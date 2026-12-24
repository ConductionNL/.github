---
name: ruben-authorised-npm-promotion-merges-and-purge
description: "On 30 Oct 2026 Ruben authorised the coordinator to promote nc-vue beta→main (npm), merge any PR in any repo it needs, and run the :8080 data purge"
metadata:
  node_type: memory
  type: feedback
  hub: hub_release-and-branch-protection
  originSessionId: e7f5038b-4a0d-433d-b9dd-e4a887517d1d
  modified: 2026-10-30T08:39:07.349Z
  visibility: public
---

Ruben, 30 Oct 2026 ~09:20: "You may promote NPM and merge anything anywhere you need. You may also do the purge."

**Why:** the screens programme had stalled at 28/74 dossiq boards because most fixes sat on nc-vue beta behind a classifier-blocked beta→main promotion, and openregister fixes sat behind a blocked .github PR. Asking each time cost hours.

**How to apply:**
- Coordinator may open and merge `beta → main` in ConductionNL/nextcloud-vue (title "chore: promote beta to main (<batches>)", merge with `--merge --admin` after the three required checks pass). The Release workflow publishes to npm (2.164.0 was the first under this rule).
- Coordinator may `--admin` merge integration PRs in any repo once the integrator verified locally. Still prefer one integration batch over several separately verified PRs touching the same files.
- The purge (R20/PURGE-27OCT/RUN-THIS.md) may be run by the coordinator: dry run first, then `--apply`. App guards that refuse a delete (e.g. dossiq's "statutory term still running") are NOT routed around; report them.
- This does not transfer to lanes: lanes still prepare, the coordinator merges ([[a-users-permission-to-the-coordinator-does-not-transfer-to-a-lane]]).
- `pgrep -f` matches its own shell when checking for phpmd before clearing ~/.pdepend; use `pgrep -f '^php .*vendor/bin/phpmd'` ([[pgrep-f-matches-the-shell-that-runs-it]]).
