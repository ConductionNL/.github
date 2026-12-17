---
name: sabre-allprop-propfind-never-carries-nextcloud-version-author
description: "An allprop PROPFIND returns only Sabre's seeded DAV: properties, so nc:version-author never arrives and a parser with a || 'Unknown' fallback shows Unknown on every file version"
metadata:
  type: reference
  node_type: memory
  hub: hub_patterns-openregister-and-ui
  harvested_from: 726ab783-c245-417f-a019-4e0b46e189f6.md
  harvest_run: 2026-11-30-0900
  visibility: public
---

20 Sep 2026, dossiq#3078, `VersionHistoryPanel` on the case Files tab. Two independent bugs, both needed fixing: `parseVersions` hard-coded `author: ''` and never parsed size, and the request was an allprop PROPFIND that leaves no slot for `nc:version-author`.

**How to apply:** name every `nc:`/`oc:` property you need in the PROPFIND body. Treat a field that always renders its fallback as suspect; it looks exactly like a server that sent nothing.
