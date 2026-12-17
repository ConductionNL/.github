---
name: docker-desktop-wsl-integration-can-drop-while-the-engine-runs
description: "docker vanished from the Ubuntu-20.04 distro while Docker Desktop's engine was alive: the docker-desktop distro read Stopped and only the WSL integration had dropped; the Windows docker.exe still reached every container"
metadata:
  type: reference
  node_type: memory
  hub: dev-environment
  harvested_from: 9c3fbe54-bb35-44e0-af4c-54fd579c3a7e.md
  visibility: public
---

2026-09-20: `docker` had no socket in this distro and `wsl -l -v` showed `docker-desktop` as **Stopped**, which looks like the destructive Docker-Desktop-dead case. It was not:

- C: had 56 GB free and the data VHDX was healthy (60.9 GB, written that day), so not the disk-full incident.
- The Windows-side engine was alive. `"/mnt/c/Program Files/Docker/Docker/resources/bin/docker.exe" ps` listed every container and could start them.
- Only the WSL integration into Ubuntu-20.04 had dropped. Proper fix: Docker Desktop, Settings, Resources, WSL integration, re-tick Ubuntu-20.04.

**How to apply:** before restarting Docker Desktop, check in this order: C: free space, the data VHDX timestamp and size, then `docker.exe ps` from Windows. If the Windows CLI answers, work through it and leave Docker Desktop alone; a restart is only needed when the engine itself is gone.

Related: [[docker-desktop-died-when-c-ran-out-under-a-dump-copy]] [[docker-desktop-bootstrap-formats-a-data-disk-it-cannot-read]] [[a-wsl-restart-breaks-single-file-bind-mounts-and-restart-always-cannot-recover]]
