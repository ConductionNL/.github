---
name: user-level-du-misses-root-owned-data-measure-via-a-container
description: "A user-level du on this box silently skips root-owned dirs (container-built node_modules, pgdata), so a 200 GB gap between df and the folder map hid in memcap-work/screens/round6 (R20 lanes 168 GB, deps-cache 42 GB); measure as root through a local docker image and remember du counts each inode once."
metadata:
  type: reference
  node_type: memory
  hub: dev-environment
  visibility: public
---

On 1 Nov 2026 the folder map summed to ~250 GB while `df` said 446 GB used. The gap was not Docker (its VM is a separate vhdx; `/var/lib/docker` inside WSL is empty) and not deleted-open files. It was root-owned content under `~` that `du` run as rubenlinde skips without a word, plus a parent dir (`memcap-work/screens`) whose `du` timed out and was dropped from the sum.

**Measure as root without sudo:** `docker run --rm -v <dir>:/m:ro nextcloud:35-apache du -xsm /m` (alpine is gone; any local image works). `memcap-work` read 268 GB that way; `screens/round6` 236 GB: `R20` 168 GB in 528 lane dirs (typical 0.3 GB), `deps-cache` 42 GB.

**Traps:** (1) `du /m/* /m/round6/*` in one call reports the children as 0 because du counts each inode once; size a level per call. (2) A timed-out parent in a sequential map is a hole, not a zero; list the children instead. (3) `deps-cache` keys are consumed by symlinks (node) and hardlinks (vendor, `cp -al`), so deleting an unreferenced key never breaks a live lane; find referenced keys with `find <lanes> -type l -lname '*deps-cache*' -printf '%l\n'`. 67 of 72 keys were unreferenced (38.6 GB).

**Reaper reach:** `reap-idle-clones.sh` needed `-maxdepth 7` to see `memcap-work/screens/round6/R20/<lane>/<app>/.git`; at depth 4 it saw 1 GB, at depth 7 76.8 GB (3-day rule). Dirty or unpushed lanes go through `archive-and-delete.sh` (commit the tree on `archive/<date>/<path>`, push to the resolved GitHub URL, verify with ls-remote, then delete).

Related: [[wsl-root-recovery-levers-2026-11]] · [[disk-cleanup-traps]] · [[parallel-du-over-home-crashed-wsl]] · [[a-scratch-clone-farm-is-not-disposable]]
