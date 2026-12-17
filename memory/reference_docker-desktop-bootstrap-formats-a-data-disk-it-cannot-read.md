---
name: docker-desktop-bootstrap-formats-a-data-disk-it-cannot-read
description: "2026-09-13: after C: filled and the Docker data VHDX threw I/O errors, Docker Desktop's wsl-bootstrap judged the disk unprovisioned and ran mkfs on it; only a failed mkfs saved 105 GB of volumes. A Docker restart is not a safe retry when the data disk is suspect."
metadata:
  type: reference
  node_type: memory
  hub: dev-environment
  visibility: public
---

Sequence on 2026-09-13: `docker cp` of a 496 MB dump onto a Docker Desktop whose `docker_data.vhdx` lives on a C: with 9 GB free → `I/O error, dev loop0` on Docker's own ISO cache (which lives ON the data disk) → daemon dead for every session → `wsl -t docker-desktop` and a Docker Desktop restart, both user-approved.

The restart's bootstrap log (`%LOCALAPPDATA%\Docker\log\host\com.docker.backend.exe.log`):
```
[wslmigrate] WSL2 disk exists / provisioning the WSL2 engine using a data disk
[distro] setting up data disk / vhdx already attached.
[wsl-bootstrap] provisioning data via data disk with id: 5298f7e3-...
[wsl-bootstrap][W] unprovisioning data: unmounting disk: no such file or directory
Error: preparing environment: provisioning data: preparing block device /dev/sdf: formatting disk: running mkfs: exit status 1
```
🔑 **"Provisioning" means "format if I cannot read a filesystem".** A data disk that has become unreadable (corruption, a stuck attach, a full host disk) is indistinguishable to the bootstrap from a brand-new one, and the bootstrap's answer to a new one is `mkfs`. The volumes of every container on the box (here: the shared Nextcloud on 8080) sit on that disk. The mkfs failed on `exit status 1` (device busy, probably the stale attach), which is luck, not a safeguard.

🔑 **When the data disk is suspect, a Docker Desktop restart is not a retry, it is a format attempt.** Stop, back up `docker_data.vhdx` (it is a plain file on C:), inspect it read-only (`wsl --mount --vhd <path> --bare` then `fsck.ext4 -n /dev/sdX`, or Hyper-V `Mount-VHD -ReadOnly`), and only then start Docker Desktop. Never click Troubleshoot → Clean / Purge data while the volumes matter.

🔑 **Docker Desktop's backend log stops when rotation fails** ("rename ... being used by another process" after a duplicate `com.docker.backend.exe`), so "no errors in the log" can mean "no log". Check the file's mtime against the clock.

Related: [[docker-desktop-died-when-c-ran-out-under-a-dump-copy]] · [[the-clone-farm-is-the-disk-and-c-is-the-real-limit]] · [[hub_ci-lies]] (a check that did not run looks like one that passed)

## Later the same day: containers exited 127 after the engine came back — how to tell a killed container from a lost disk (2026-09-13)

After a second engine outage, `docker version` answered again but `nextcloud` AND `conduction-postgres` both sat at `Exited (127)`. Exit 127 is "command not found", which is also what a container reports when its image layers or volume are not there, so it cannot be read as "just stopped". Postgres failing too is the tell that it is not our bind mounts, since its entrypoint touches none.

🔑 **Before starting a container after an outage, prove the data is there, READ-ONLY. Starting postgres against an EMPTY recreated volume initialises a fresh cluster over where the real one belongs.** In order, none of which writes:

1. `docker logs --tail` on each: did they end CLEANLY (normal checkpoints, normal HTTP) or on I/O errors? Here both ran normally until the same second, which is a kill, not a crash.
2. `docker images` and `docker volume ls`: are the image and the named volumes still listed?
3. Mount the DB volume read-only and look for a real cluster:
   `docker run --rm -v openregister_db:/v:ro alpine sh -c 'cat /v/PG_VERSION; du -sh /v'`
   → `16`, `1.4G`. An empty or missing `PG_VERSION` means STOP.

Only then `docker start conduction-postgres`, wait for `pg_isready`, confirm rows (`SELECT count(*) FROM oc_users` → 17), then `docker start nextcloud`. It served in ~10 s, `needsDbUpgrade: false`.

⚠️ **Starting a stopped container is not the Docker Desktop restart this note warns about.** The `mkfs` path is the wsl-bootstrap provisioning the data disk on an engine restart; `docker start` does not go near it. That is what made starting safe here once the three checks passed, and it is why a Docker Desktop restart still was not.

Related: [[the-instrument-answers-about-something-adjacent]] (exit 127 answers "the entrypoint did not run", not WHY).

## 2026-09-15: power loss, and the read-only check that made the start safe WITHOUT a backup
Windows logged **Kernel-Power event 41** at 09:29 (unclean shutdown). WSL came back, Docker Desktop did not (`docker` "could not be found in this WSL 2 distro", `docker-desktop` distro Stopped). The backup this note asks for was impossible: `docker_data.vhdx` is 104 GiB and C: had 16 GB free. What worked, all from the Ubuntu shell, no admin prompt and no Linux password:
1. **Why it stopped:** `wevtutil.exe qe System /c:5 /rd:true /f:text /q:"*[System[(EventID=6005 or EventID=6006 or EventID=6008 or EventID=1074 or EventID=41)]]"`. The backend log ended in routine idle traffic, which is a kill, not a crash.
2. **Attach without mounting:** `wsl.exe --mount --vhd 'C:\Users\ruben\AppData\Local\Docker\wsl\disk\docker_data.vhdx' --bare`. It appears as a new `/dev/sdX` (256G) in `lsblk`.
3. **Read-only check as root:** `wsl.exe -d Ubuntu-20.04 -u root -- fsck.ext4 -n -f /dev/sdX` took about 2 min and exited 0. Only "extent tree could be shorter" (cosmetic) and "Free blocks count wrong" (expected: `-n` does not replay the journal after a power loss). No pass 1-4 errors means a readable filesystem, so the bootstrap mounts rather than formats it.
4. **Detach:** `wsl.exe --unmount '\\?\C:\...\docker_data.vhdx'`, or Docker Desktop cannot attach it.
5. **Start:** `cmd.exe /c start "" "C:\Program Files\Docker\Docker\Docker Desktop.exe"`, run from `/mnt/c/Users/ruben` (cmd refuses a UNC cwd). The engine answered in about 45 s, and every container (nextcloud, conduction-postgres, n8n, intelligence-db) came back on its own restart policy with no stale bind mount this time. `oc_users` = 17, no upgrade needed.

**2026-11-22:** three WSL crashes in one afternoon with C: at 98% (29 GB free). The hog was a forgotten test stack: Docker volume `cmp-ceph-var` alone held 107 GB. Check `docker system df -v` (volumes sorted by size) before deleting lane folders; `df /` inside WSL does not show Docker's data VHDX at all. Deleting volumes frees space inside the VHDX, but C: only grows back after compacting it from Windows.
