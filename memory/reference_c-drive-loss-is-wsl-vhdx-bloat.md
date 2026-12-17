---
name: c-drive-loss-is-wsl-vhdx-bloat
description: "When C: keeps shrinking although deleting files inside WSL frees space, the cause is the WSL and Docker virtual disks growing on C: and never shrinking; measured 13 Oct 2026"
metadata:
  node_type: memory
  type: reference
  originSessionId: 47dfbae6-4ab7-4e69-8834-7d260b08c51c
  modified: 2026-10-13T19:41:25.721Z
  hub: dev-environment
  visibility: public
---

Measured 13 Oct 2026: C: fell from 40 to 21 GB free in a few hours while lanes deleted their `vendor/` and `node_modules/`. Deleting inside WSL frees space inside the virtual disk, not on C:.

- WSL distro disk: `C:\Users\ruben\AppData\Local\Packages\CanonicalGroupLimited.Ubuntu20.04LTS_79rhkp1fndgsc\LocalState\ext4.vhdx` was 544.8 GB while `df /` in WSL showed 397 GB used.
- Docker: `C:\Users\ruben\AppData\Local\Docker\wsl\disk\docker_data.vhdx` was 78.9 GB for ~38 GB of data. `docker image prune -a` only freed 1.7 GB (shared layers) and does not shrink the file.

**Fix (Ruben's action, stops every session, Docker and :8080):** stop Docker Desktop, `wsl --shutdown`, then in admin PowerShell `Optimize-VHD -Path <vhdx> -Mode Full` for both files. Expected return ~190 GB.

**How to apply:** when C: drops below the 50 GB floor, measure both vhdx sizes against `df /` before deleting anything; tell Ruben the compaction numbers instead of pruning other sessions' Docker images. Related: [[parallel-du-over-home-crashed-wsl]], [[disk-cleanup-traps]].

Extra space without stopping anything (Ruben approved, 14 Oct 2026): the Windows temp folder held 13.6 GB of deletable items: a stale WSL swap file (8.2 GB; check which swap vhdx is current after a WSL restart before deleting), WSL crash dump files (3.3 GB) and DiagOutputDir (2.1 GB). Docker container log sizes cannot be read from WSL, they live in Docker Desktop's VM. Removing unused images freed only 1.7 GB because of shared layers.

- 2026-11-23 harvest (session e7f5038b, 24-25 Oct 2026): the reverse also holds. Docker's data vhdx on C: was 93 GB with about 34 GB free inside; new growth fills that free space first, so a shillinq upgrade (which grew the disk by 38 GB on 11 Oct) cost only 0.3 GB of C: and C: stayed at 40 GB free. Before refusing work for disk, compare the vhdx's internal free space with the expected growth. Reclaiming the space means stopping Docker (and :8080) to compact, which only Ruben may approve.
