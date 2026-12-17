---
name: parallel-demo-measurements-eat-c-and-time-out-postgres
description: "Three demo measurements in parallel (3 Dec) ate ~14 GB of C: in 1.5 h, timed out pg_ctl stop in the db image build and preceded a crash; measure one demo at a time even though measure-once.sh now has per-demo locks."
metadata:
  node_type: memory
  type: reference
  hub: dev-environment
  originSessionId: 2596028d-e569-4410-9053-b80d05c0d374
  modified: 2026-12-03T22:17:04.109Z
  visibility: public
---

On 3 Dec 2026 (13:00-14:50 UTC) Ruben asked to run every demo measurement at once. measure-once.sh got a lock per demo (`measure-<demo>.lock`), a checkout per demo, a per-commit app build lock and a 6 GB memory floor, and kvk, zuiddrecht and frankendesk ran side by side.

What it cost:
- C: went from 34 GB to 6 GB in about 1.5 h; the WSL `ext4.vhdx` (548 GB) and `docker_data.vhdx` (177 GB) grew and never give space back. Freeing inside Docker or WSL afterwards did not move C:, which then sat at 3 GB.
- The db image build's `pg_ctl -w -m fast stop` outlasted its 60 s default under the shared disk load (`server does not shut down`), so kvk and frankendesk failed. measure.sh now writes `pg_ctl -w -t 600 -m fast stop` into the generated `.Dockerfile-measure`.
- The laptop crashed around 17:50 local with the kvk and Baarn runs mid-build; neither produced a report.

**Rule:** run demo measurements one at a time, even though the per-demo locks allow more; check `df -BG /mnt/c` before each build and start nothing under 8 GB. Only compaction returns C: space, and that shuts the session down, so it is Ruben's step.

Related: [[docker-desktop-vhdx-grows-despite-internal-free-space]] · [[c-drive-loss-is-wsl-vhdx-bloat]] · [[zuiddrecht-demo-repo]] · [[parallel-webpack-builds-oom-restart-containers]]
