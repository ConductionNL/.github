---
name: an-app-formatter-may-not-shadow-a-nc-vue-built-in-and-an-old-lock-hides-board-fixes
description: "nc-vue 2.151 added a built-in `isoDuration` and an app formatter of the same name is refused; and pipelinq locked nc-vue 2.117.0 so no board-look fix reached it."
metadata:
  type: reference
  node_type: memory
  hub: hub_platform
  harvested_from: e7f5038b-4a0d-433d-b9dd-e4a887517d1d.md
  harvest_run: 2026-11-23-0900
  visibility: public
---

28 Oct 2026.
- pipelinq `contactDuration` formatter had to be renamed `callDuration` when the bump to nc-vue ^2.151.0 landed (a built-in cannot be shadowed). After any nc-vue bump run the manifest and formatter specs for the new built-in names.
- pipelinq development locked `@conduction/nextcloud-vue` 2.117.0 while npm latest was 2.151.0, so none of the 24t1x to 24t2f board-look fixes reached pipelinq. The bump PR (pipelinq #2590, check:strict green, one test stub fixed) was the biggest single lever before the first pipelinq measurement.
**How to apply:** before measuring or triaging an app against the boards, read its nc-vue lock version first.
