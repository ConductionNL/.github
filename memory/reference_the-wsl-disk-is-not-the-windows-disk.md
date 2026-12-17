---
name: the-wsl-disk-is-not-the-windows-disk
description: "Free space lives on TWO capped VHDX files, not one big drive - and a VHDX never shrinks when you delete files"
metadata:
  type: reference
  node_type: memory
  hub: dev-environment
  visibility: public
---

"We have almost a terabyte" was wrong in three independent ways (measured 2026-08-24):

1. **The WSL distro disk is capped far below the host drive.** `/dev/sdd` is **251 GB**, not 952 GB. It was 234 G used / **4.8 G free (99%)**. The 952 G figure is `C:` (itself 94% full, 58 G free) — WSL only sees its own `ext4.vhdx`.

2. **Docker does NOT live on the WSL disk.** `/var/lib/docker` here is **16 K**. Docker Desktop keeps everything in a *separate* `docker_data.vhdx` on `C:` (202.7 GB). So `docker system df` and `df -h /` describe **different disks** — freeing one does nothing for the other. (Same trap as [[docker-prune-frees-the-vm-not-the-wsl-disk]].)

3. 🔴🔥 **A VHDX GROWS BUT NEVER SHRINKS.** Docker's live data totalled **103 GB** (17 GB images + 4 GB containers + **82 GB volumes**) while `docker_data.vhdx` had grown to **202.7 GB** — **~100 GB of dead space** from long-deleted images/volumes that Windows will never get back without an explicit compact. `docker system prune` reclaims space *inside* the file; it does not return it to the host.

**"A couple of images" was the wrong thing to look at**: images were only 17 GB. **Volumes were 82 GB**, and ~10 abandoned e2e rig volumes (`*-e2e-rig_*-nc-data`, `larp2`, `sqnm`, `sq2619`…) still showed `RECLAIMABLE 0B` because their containers were *still running* from earlier sessions. **A stopped-but-present container pins its volume against every prune.**

**How to measure it fast** — `du -x` over ~11 M inodes takes >10 min. Go category-first, not tree-first:
`find /home -xdev -type d \( -name node_modules -o -name .git -o -name vendor \) -prune -print` then size that list.
⚠️ **`du --files0-from=-` needs `-s`** — without it du prints every nested subdir and the sum double-counts: my first pass reported **782 GB on a 234 GB disk** (158 dirs read as 580,240).

On this box that split the WSL disk as: **node_modules 67.6 GB · .git 28.2 GB · vendor 27.1 GB = 123 GB regenerable**, the rest ~20 abandoned scratch clone farms in `$HOME` ([[scratchpad-tmp-is-wiped-on-restart]] is why they were cloned to durable paths in the first place).
