---
name: docker-desktop-images-do-not-live-on-home
description: On this WSL2 box Docker Desktop stores images/volumes in its own VM disk (250 GB, ~177 GB free), so `df /home` at 98% says nothing about whether a stack can be pulled
metadata:
  type: reference
  node_type: memory
  hub: dev-environment
  visibility: public
---

`df -h /home` showed 12 GB free and I planned a whole competitor lane (Zaaksysteem) as "code-only fallback until GZAC is torn down", sequenced pulls, and asked for container deletions, all on a wrong instrument. Docker Desktop's root (`/var/lib/docker`) is inside its own VM: `docker run --rm alpine df -h /` showed 250 GB with 177 GB free. Pulling 6 GB of images moved `/home` by nothing; the 2 GB that did move were git clones.

**Why:** the WSL distro disk (`/dev/sdd`) and Docker Desktop's `docker-desktop-data` vhdx are different files on the Windows host. `docker system df` numbers are about the VM disk.

**How to apply:** before sizing a docker workload, run `docker run --rm alpine df -h /` (the VM) AND `df -h /home` (clones, node_modules, screenshots). Only the second one is the 98% disk. Related: [[a-wrong-measurement-is-worse-than-a-short-exemption-list]].
