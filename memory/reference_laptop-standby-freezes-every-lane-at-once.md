---
name: laptop-standby-freezes-every-lane-at-once
description: "Laptop standby froze every running lane for about 80 minutes on 2026-10-05; the tell is that all lanes' last activity shares one timestamp and syslog shows clock jumps, and they resume by themselves"
metadata:
  type: reference
  node_type: memory
  hub: dev-environment
  harvested_from: c16bbb9a-fbd5-4a4c-8e6d-f8e40d55819f.md
  harvest_run: 2026-10-19-0900
  visibility: public
---

2026-10-05: all lanes stopped at the same moment and resumed about 80 minutes later without a restart. Tell: every lane's last activity has the same timestamp; syslog shows clock jumps. Not a crash, not a rate limit.

**How to apply:** do not relaunch lanes on that pattern; wait or check syslog. Ask Ruben to keep the laptop awake during long runs. (Standby can also wipe `/tmp`; see [[the-session-scratchpad-does-not-survive-a-wsl-restart]].)
