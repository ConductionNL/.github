---
name: or-status-lifecycle-guard-null-transition
description: OpenRegister status lifecycle guard blocks null→status on UPDATE; only creation can set an initial status
metadata:
  node_type: memory
  type: reference
  originSessionId: fe12e849-7c7d-4c4b-95b3-58a555ebb39c
  hub: or-gotchas
  visibility: public
---

OpenRegister enforces a status-lifecycle transition guard on schemas that define one (e.g. procest `case`). On **UPDATE** (PUT), moving `status` from `""`/null to any status id returns **422 `lifecycle-invalid-transition`** ("No transition allows moving status from '' to <id>") — there is no entry transition from null, and even the caseType's `initialStatus` id is rejected on update.

**Creation (POST) bypasses the guard** — an object can be created with a valid status directly (returns 201). So to fix an existing object stuck at null status (or pointing at a wrong-type/foreign status), **delete it and recreate** with the same fields + a valid status from its own workflow. Recreation mints a new id.

Also: status types in procest are defined **per case type** (`statusType.caseType` FK). A case's status must be a status id whose `caseType` matches the case's own type; cross-type status references are invalid data. Seen 2026-07-09 fixing procest demo cases with null / cross-type statuses. Related: [[scholiq-env-and-or-gotchas]] (lifecycle-guard on reimport).
