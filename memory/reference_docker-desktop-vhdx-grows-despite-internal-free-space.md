---
name: docker-desktop-vhdx-grows-despite-internal-free-space
description: "Docker Desktop's docker_data.vhdx on C: grew ~4 GB per local image build even while the Docker disk showed ~119 GB free inside: internal free space is NOT reused, C: free is the real limit"
metadata:
  type: reference
  node_type: memory
  hub: dev-environment
  visibility: public
---

1 Dec 2026: I lowered the local measure script's disk guard from 6 to 3 GB on C: reasoning that Docker's disk had ~119 GB free inside (`docker run --rm alpine df -h /`) so builds would reuse allocated space. Wrong: one kvk-demo apps build grew `C:\Users\ruben\AppData\Local\Docker\wsl\disk\docker_data.vhdx` from ~151 to ~168 GB over the day and took C: from 5.1 GB to 829 MB free. Deleted files inside the vhdx do not return blocks to the file, and new writes land on fresh blocks.
**How to apply:** guard on C: free (`df /mnt/c`), never on Docker's internal free; keep the guard at >= 6 GB; before local image builds check C: has room for ~5 GB growth. Only `wsl --shutdown` + compaction (`wsl --manage <distro> --set-sparse true`, Docker Desktop "sparse VHD" / Optimize-VHD) gives space back. Related: [[bashrc-exports-a-stale-WORK-path]], [[dev-environment]].
