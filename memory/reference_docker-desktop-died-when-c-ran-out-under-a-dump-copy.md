---
name: docker-desktop-died-when-c-ran-out-under-a-dump-copy
description: "2026-09-13: docker cp of a 500 MB pg dump into a container, while a Frappe stack pulled, grew docker_data.vhdx on a C: with 9 GB free; the daemon died for EVERY session (8080 included), the CLI SIGBUSed on I/O errors from Docker Desktop's own ISO"
metadata:
  type: reference
  node_type: memory
  hub: dev-environment
  visibility: public
---

At 11:01 on 2026-09-13 I ran `docker cp data/intelligence-2026-08-26.pgdump intelligence-db:/tmp/` (496 MB) and `pg_restore` inside the container while batch 9 was pulling a Frappe stack. `docker_data.vhdx` on C: was modified that minute (105.7 GB); C: had 9.2 GB free. Every `docker` call then returned `500 Internal Server Error for API route ... /var/run/docker.sock`, `docker` itself crashed with `SIGBUS`, and `dmesg` showed `I/O error, dev loop0` on `docker-wsl-cli.iso`. **Every container on the box was down**: the shared Nextcloud on 8080, another session's `rl2-dq-nc` on 8663, both lanes' stacks. The Windows `docker.exe` hung too; `com.docker.backend.exe` was still listed. Recovery was a Windows-side restart: `powershell.exe Get-Process 'Docker Desktop','com.docker.backend','com.docker.build' | Stop-Process -Force; Start-Process 'C:\Program Files\Docker\Docker\Docker Desktop.exe'`.

🔑 **A write INTO a container is a write to `docker_data.vhdx` on C:, and C: is the limit.** Copy dumps in via a bind mount from the Linux disk (`-v $PWD/data:/data:ro`), never `docker cp`. Check `df /mnt/c` before any pull or copy over a few hundred MB, not `df /`.

🔑 **Every session shares one daemon.** A Docker fault caused in one lane is not "my stack failed": test `curl --unix-socket /var/run/docker.sock .../info` and the shared ports before blaming the app under test, and message every Docker-bound agent to stop calling docker before restarting.

Related: [[the-clone-farm-is-the-disk-and-c-is-the-real-limit]] · [[pkill-by-name-kills-other-sessions-runs]] · [[hub_platform]]

## Recurrence 2026-12-08 (~18:00 UTC)
It happened again. To serve launchpad into an empty bind mount without recreating the container, I ran `docker cp` with a 170 MB tar of a launchpad build, then `occ upgrade`. Every docker CLI call then died with SIGBUS, :8080 went to 000, and C: showed 52 MB free (docker_data.vhdx is 179 GB on C:). Nothing in that agent's brief pointed at this leaf. 🔑 Run `df -h /mnt/c` before ANY `docker cp` or large in-container write. An empty bind mount needs `docker restart nextcloud` (dev-environment.md), not a copy.
