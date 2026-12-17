---
name: portaliq-build-terminated-by-its-embed-bundle-budget-not-the-sax-warning
description: "portaliq's development build failed because its public embed bundle grew 88 bytes past a deliberate 164 KiB budget after an nc-vue update; the loud `sax`/Node `stream` message was only a warning and sent the first diagnosis the wrong way."
metadata:
  type: reference
  node_type: memory
  hub: hub_build-deps-e2e
  harvested_from: e7f5038b-4a0d-433d-b9dd-e4a887517d1d.md
  harvest_run: 2026-11-23-0900
  visibility: public
---

1 Nov 2026: windows kept portaliq's old JavaScript because its development build failed. The first diagnosis blamed a new dependency (`sax`) needing Node's `stream` module. Lane BUILD-PT0 found the real failure: the public embed bundle has a deliberate 164 KiB size budget, and the nc-vue update pushed it 88 bytes over. The fix raised the budget to 166 KiB (measurement noted) and silenced the warning, adding 0 bytes. A separate run had died "Terminated" from the OOM killer, which is memory, not code.
**How to apply:** when a webpack build fails, read for the line that actually errors (performance budget, OOM "Terminated") before acting on the most visible warning. An nc-vue bump can tip portaliq's embed budget.

Related: [[hub_build-deps-e2e]]
