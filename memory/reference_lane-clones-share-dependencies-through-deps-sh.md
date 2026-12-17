---
name: lane-clones-share-dependencies-through-deps-sh
description: Lane clones get node_modules/vendor in seconds from ~/memcap-work/screens/round6/tools/deps.sh (lockfile-keyed read-only cache) instead of queueing npm ci/composer install in heavy.sh
metadata:
  node_type: memory
  type: reference
  hub: hub_build-deps-e2e
  originSessionId: e7f5038b-4a0d-433d-b9dd-e4a887517d1d
  modified: 2026-10-22T14:10:14.050Z
  visibility: public
---

22 Oct: half the jobs in the 2–3-slot `tools/heavy.sh` queue were `npm ci` / `composer install` of the SAME lockfile in different lane clones (a cold dossiq or nc-vue install is ~1,000 s). TOOLS-CACHE built `~/memcap-work/screens/round6/tools/deps.sh [node|composer|all] [--hardlink] [--status]`: cache in `round6/deps-cache/<repo>/<node|composer>-<sha16 of lockfile>…`, built once under a per-key flock via heavy.sh, then read-only; a second clone links in ~5–20 s. README: `R20/TOOLS-CACHE/README.md`.

**How to apply:** put "run tools/deps.sh in your clone instead of npm ci / composer install" in every lane brief. Composer vendor is a HARDLINK copy (a symlinked vendor makes PHP's autoloader load the cache's paths). Do not `npm install --no-save` over a linked tree; swap the one symlink. Also: borrowing another clone's node_modules with a DIFFERENT lockfile gave false reds (nc-vue 2.114 vs 2.125) — check the installed version matches the lock before trusting a red.

**3 Nov (Ruben, relayed by apps-extra-d9):** full `npm install` per lane filled the WSL root to 20 GB free (sig-lanes 140 GB, round6/R20 139 GB). Rules for every coordinator: no lane with a full npm install, use deps.sh; remove your own finished lanes; never `git clone --shared` from a lane that may be reaped. Lanes idle 1+ day were reaped (dirty ones archived first); the nightly reaper covers sig-lanes on a 3-day rule. A vanished lane's tree is on GitHub at `archive/2026-11-03/<path>`.
