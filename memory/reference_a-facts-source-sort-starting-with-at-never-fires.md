---
name: a-facts-source-sort-starting-with-at-never-fires
description: "An nc-vue facts-widget source with sort \"@self.created\" never sends its request (any \"@\" string reads as an unfilled token), so the card silently shows its empty state"
metadata:
  node_type: memory
  type: reference
  hub: hub_ui-layer-traps
  originSessionId: e7f5038b-4a0d-433d-b9dd-e4a887517d1d
  modified: 2026-10-28T04:56:22.284Z
  visibility: public
---

In nc-vue's facts widget every source string that starts with `@` is treated as a token still to be filled, so a source with `sort: "@self.created"` waits forever and **no request is sent**. The card then renders its empty state ("Nog niet geteld" on pipelinq's PqKassadienst) while the API holds the data. Found by PQ-L5 on 28 Oct 2026: a network probe showed no cashDiff request at all.

Fix: sort on OpenRegister's `_created` (same ordering). pipelinq has a manifest test that fails when a facts card sorts on an `@` field, and nc-vue `feat/facts-tiles-notice-reason` stops reading `sort` as a token.

When a card shows "empty" but the API has rows, check the network panel for a missing request before suspecting data.

Related: [[hub_ui-layer-traps]]
