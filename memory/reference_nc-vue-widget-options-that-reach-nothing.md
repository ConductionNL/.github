---
name: nc-vue-widget-options-that-reach-nothing
description: "Several nc-vue widgets silently ignored a config option because they copy a fixed key list, read only injected context, or only reload on one trigger; the manifest was valid and the page rendered."
metadata:
  type: reference
  node_type: memory
  hub: hub_patterns-openregister-and-ui
  harvested_from: e7f5038b-4a0d-433d-b9dd-e4a887517d1d.md
  harvest_run: 2026-11-23-0900
  visibility: public
---

Found 27 Oct 2026 while chasing board-vs-live diffs:
- `CnObjectListWidget` copied a fixed list of column keys to its table and dropped `emptyValueBy`, so "Verleend" had no retention period although the fix was queued (nc-vue 1fdb3e08d8).
- `CnMenuWidget` read `@objectId` only from injected context; the side column passes `objectId` and `objectData` as props, so counts and `visibleIf` never resolved (a0835b25).
- `CnEmailTab` reloaded only when the record id changed and skipped loading while register or schema were empty; on the detail page the id is set first, so the linked-mail list never loaded and no request was sent (b41c5f797b).
- Bulk action `handler: open-modal` only emitted an event nothing listened to, so the button did nothing (70e7792ad5).
- A queued fix can also be absent from the deployed batch (24t2f missed d58aab9956; 24t2g and b50 not cut so `git merge-base --is-ancestor` cannot confirm anything): read the batch's merge list, not the queue line.
**How to apply:** when a documented option has no visible effect, check the widget's prop/key whitelist and context source before changing config; add a test that the option reaches the child.

Related: [[manifest-widgetkey-phantom-and-renderer-bypass]]
