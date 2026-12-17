---
name: run-shm-is-wiped-by-a-wsl-restart
description: "/run/shm is RAM-backed tmpfs: a WSL restart empties it, so render frames, stills and helper scripts kept only there are lost; keep scripts and results under ~ and use /run/shm for scratch only"
metadata:
  type: reference
  node_type: memory
  hub: dev-environment
  harvested_from: d952d9bc-5771-4d93-948b-14b3d5bd1f78.md
  harvest_run: 2026-10-19-0900
  visibility: public
---

The film lanes (2026-09-28 to 10-01) rendered stills and frames into `/run/shm/<lane>-<round>/` and
also kept their dump and audit scripts there. After a WSL restart all of it was gone: a lane's dump
script, every earlier render dir, and a finished Dossiq render not yet copied out. The lanes rebuilt
their inputs from the review pages' copies of the stills and rendered again from scratch.

`/run/shm` is tmpfs, so it lives in RAM: fast for frames, but emptied on every restart, and what sits
there counts against the RAM whose exhaustion crashes WSL
([[one-runaway-node-process-ooms-wsl-even-with-one-lane]]).

**How to apply:** use `/run/shm` only for regenerable scratch during one render. Keep scripts, audit
tools, finished mp4s and anything a later step reads under `~/memcap-work/...` or commit it, and copy a
render out of `/run/shm` as soon as it finishes. After a WSL restart, check `uptime` and assume
`/run/shm` is empty. See also [[memcap-work-folders-get-deleted]] (~ is safer, not safe).
