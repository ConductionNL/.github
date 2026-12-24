---
name: a-pinia-on-action-observer-dies-with-the-component-that-created-the-store
description: "A Pinia `$onAction` observer is removed when the component that first created the store unmounts, so nextcloud-vue plugins that remember the last list query lose it and later refetches drop page size and filters."
metadata:
  type: reference
  node_type: memory
  hub: hub_ui-layer-traps
  harvested_from: e7f5038b-4a0d-433d-b9dd-e4a887517d1d.md
  harvest_run: 2026-11-23-0900
  visibility: public
---

Found 2026-10-21 (R20-LISTS, nextcloud-vue branch fix/live-refetch-keeps-list-params, merged in batch 20 / PR #1819).
- Symptom on dossiq: the cases table went from 20 rows to all 297 about 4 seconds after load, the pager sat about 19,000 px down. After a live-update hint the list re-fetched with no `_limit` and no filters.
- Cause: the liveUpdates plugin remembers the list's last query through a store `$onAction(cb)` observer. Pinia drops that observer when the component scope that first created the store unmounts, so the remembered query is empty. The logs plugin's auto-refresh had the same flaw.
- Fix: register both observers detached, `$onAction(cb, true)`, in `liveUpdates.js` and `logs.js`.
**Why:** it surfaced only as a pixel-diff item (table height 19310, unpaired pager) and looks like a CSS bug.
**How to apply:** any store plugin that keeps state from `$onAction`/`$subscribe` must pass `true` (detached) as second argument, or the state silently empties once the first page unmounts. If a list suddenly grows to all rows seconds after load, suspect a refetch that lost its params.

Related: [[ncvue-usemodel-kebab-listener-silently-dead]]
