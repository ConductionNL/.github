---
name: pdepend-cache-grows-to-tens-of-gigabytes
description: "~/.pdepend (phpmd's metrics cache) reached 55 GB on 14 Oct and gives STALE phpmd verdicts; delete it, run phpmd with HOME=<empty dir>"
metadata:
  node_type: memory
  type: reference
  originSessionId: 726ab783-c245-417f-a019-4e0b46e189f6
  modified: 2026-10-14T19:54:04.319Z
  hub: dev-environment
  visibility: public
---

`~/.pdepend` is the cache phpmd (via pdepend) writes for every analysed tree. Every lane clone adds its own entries and nothing prunes them. On 14 Oct 2026 it held **55 GB**, the largest single consumer when WSL was down to 27 GB free and C: to 41 GB (the vhdx bloat of [[c-drive-loss-is-wsl-vhdx-bloat]]). Deleting it took WSL from 28 GB to 83 GB free.

It also lies: three lanes on 12 to 14 Oct saw `composer phpmd` print findings for code they had already fixed (a split method still reported with its old complexity). A run with `HOME` pointed at an empty directory showed the true verdict.

**How to apply:** when disk is tight, `du -sh ~/.pdepend` first; it is safe to delete (cache only). In every lane brief: run phpmd with `HOME=<empty dir inside the clone>` and delete that dir afterwards. Related: [[parallel-du-over-home-crashed-wsl]] (measure one directory at a time).

- 28-29 Sep 2026: lanes moved `.pdepend` to `/dev/shm/<lane>` through a symlink in a private HOME. A WSL or session restart empties /dev/shm, so the symlink dangles.
- After that, the first phpmd run gives a false result, and check:strict can exit 1 within a second ("Could not open input file"). After any restart, `mkdir -p /dev/shm/<lane>-pdepend` and recreate the composer link before the first gate run.
- A warm cache also reported the previous run's classes again (humaniq #538, shillinq #1783); a cold rerun gave the true 0. See [[run-shm-is-wiped-by-a-wsl-restart]].
