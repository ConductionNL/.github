---
name: live-slice-memory-cap-kills-big-webpack-builds
description: "tools/live-build.sh runs in systemd live.slice (MemoryHigh=7G, MemoryMax=8G); decidiq/launchpad webpack needs ~9.7 GB at Terser, so the build throttles and never finishes — build in its own scope"
metadata:
  node_type: memory
  type: reference
  hub: dev-environment
  originSessionId: e7f5038b-4a0d-433d-b9dd-e4a887517d1d
  modified: 2026-10-24T19:19:08.538Z
  visibility: public
---

24 Oct 2026, EXSET-LAND window: decidiq's :8080 build was "Terminated" for days, so the mount ran a 21 Oct js/ bundle (old nc-vue CSS overriding dossiq's Besluiten tab).

Cause: `~/memcap-work/screens/round6/tools/live-build.sh` runs inside `live.slice` with MemoryHigh=7G / MemoryMax=8G. decidiq's webpack peaks ~9.7 GB at the Terser step; at 7 GB the kernel throttles it (stuck ~7.5 GB, disk wait, swap fills). A bigger Node heap does not help. launchpad's failed build is probably the same.

Fix that worked: `systemd-run --user --scope -p MemoryMax=12G` with a 10 GB Node heap and `--no-devtool` (old .map files then stay stale). Build exit 0 in 4:11.

Also: an app rebuilt on :8080 still carries the nc-vue version its own package-lock pins (decidiq pinned 2.120.0), so a rebuild alone does not pick up newer library CSS. Related: [[occ-upgrade-on-a-mounted-clone-can-wipe-src]].
