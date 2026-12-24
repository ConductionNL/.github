---
name: flow-board-test-with-a-case-must-be-a-dry-run
description: "nextcloud-vue's flow board 'Testen met een zaak' started a real run (changing the case and sending mails) until a dry-run endpoint existed; OpenRegister PR #4753 adds POST /api/flows/{id}/dry-run."
metadata:
  type: reference
  node_type: memory
  hub: or-gotchas
  harvested_from: e7f5038b-4a0d-433d-b9dd-e4a887517d1d.md
  harvest_run: 2026-11-23-0900
  visibility: public
---

2026-10-22 (R22-DASH). OpenRegister had no simulate mode (the only "preview" was run-version migration).
- Endpoint: `POST /api/flows/{id}/dry-run` with `{register, schema, objectId}`, gated by `flow.update`. It runs the real `FlowEngine` with a `PreviewStepDispatcher`; only nodes implementing `IFlowSideEffectFree` run (set-fields, switch, route, filter, merge, explode, end, triggers); other nodes implement `IFlowNodePreview` (object-write, send-email, send-notification, send-talk-message) or are reported "would run". Nothing is written or sent, the object is read with `_audit: false`.
- nextcloud-vue `feat/flow-page-dry-run` makes the board's test button call `store.dryRun`, never `store.run`; dialog says "Nothing is changed or sent."
**How to apply:** any "test this flow on a record" button must go through the dry-run; check which build :8080 runs before testing it on a live case.

Related: [[human-workflows-on-or-flow]] [[one-set-of-flow-screens]]
