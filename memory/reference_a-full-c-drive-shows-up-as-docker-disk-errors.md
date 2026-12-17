---
name: a-full-c-drive-shows-up-as-docker-disk-errors
description: When Docker/WSL on the laptop throws I/O errors (loop0 docker-wsl-cli.iso read errors, SIGBUS in docker, engine 500, EXT4 write errors on sdf), check `df -h /mnt/c` FIRST - on 15 Dec 2026 C: was 100% full and two reboots did nothing
metadata:
  type: reference
  hub: dev-environment
  visibility: public
---
15 Dec 2026, evening. The symptoms appeared in this order:
1. `dmesg` I/O errors on loop0 (`docker-wsl-cli.iso`);
2. every `docker` call ended in SIGBUS, and a build broke off with "Input/output error";
3. the engine answered 500;
4. after a reboot the errors came back;
5. finally there were WRITE errors on `/dev/sdf` (Docker's 256 GB data disk), including "EXT4-fs (sdf): I/O error while writing superblock".

The cause was `df -h /mnt/c`: **C: 952G used, 0 free, 100%**. The WSL disk (sdd, 512 GB) and Docker's data disk (sdf) are vhdx files on C:, and they cannot grow on a full drive. Two laptop restarts did not help, because the drive was still full.

**Rule:** at the first sign of Docker/WSL I/O errors, run `df -h /mnt/c` before anything else. Do not reboot and do not reinstall Docker; first free space on C:. Stop builds while the drive is full: writes to a vhdx on a full host disk corrupt it. Deleting files inside WSL or `docker prune` does not give C: space back until the vhdx is compacted (wsl --shutdown, then Optimize-VHD or diskpart compact). Related: [[dev-environment]], [[two-agents-in-one-checkout-corrupt-each-others-runs]].
