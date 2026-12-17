---
name: a-rejected-schema-import-poisons-the-shipped-baseline
description: "OpenRegister recorded a schema's shipped baseline BEFORE the write; when that write was rejected the next import read live-vs-baseline as an admin's local edit and kept the OLD properties while writing the NEW version (fixed openregister#4280; a poisoned instance needs the baseline row deleted)"
metadata:
  type: reference
  node_type: memory
  hub: or-gotchas
  harvested_from: cba7bd20-45b6-47b7-91a6-d15d3b41d193.md
  visibility: public
---

2026-10-04, portaliq `portalPage` schema on :8090.

1. The 0.56.0 import was rejected ("Invalid type": a property typed as a union `["object","string"]`; the importer accepts one type string only). It still answered 200 and moved the register and schema version rows.
2. `ShippedConfigurationGuard::guardSchemaUpdate()` had already called `baselines->record()` with the incoming definition before `schemaMapper->updateFromArray()` threw.
3. On the fixed 0.4.1 import, `GuardedDescriptorMerge::merge()` saw live != baseline and incoming == baseline, treated the difference as LOCAL EDITS and kept the old live values. The schema row showed the new version with the old properties; log line "kept its local definition".

Fix openregister#4280 (merged): record the baseline only after the write succeeds. It does not heal an instance that already has a stale baseline. Repair: back up, then delete the row in `oc_openregister_config_values` where `layer='subject'`, `layer_ref='schema:<slug>'`, `config_key='schema.shippedBaseline'`, then re-import (`occ maintenance:repair` or the app's settings/load).

**How to apply:** prove a schema import by the stored `properties` and by the log (no new `PARTIAL IMPORT`, no "kept its local definition"), never by the 200 or the version row.

Related: [[a-schema-fragment-without-a-slug-is-rejected-and-the-reimport-says-success]] [[annotation-only-schema-change-never-deploys]]

- 5 Oct 2026: the same guard also kept a live access rule as if it were a local edit. The learniq learner-profile schema lacked its shipped self-read rule, so every learner got a 404 on their own record.
- openregister #4348 added `occ openregister:schema:reset-to-shipped <schema> <part> [--apply --actor=<admin>]` and admin `GET/POST /api/schemas/{id}/shipped-baseline/reset`. It resets one part per call and only previews without `--apply`.
