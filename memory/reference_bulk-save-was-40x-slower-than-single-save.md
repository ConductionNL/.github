---
name: bulk-save-was-40x-slower-than-single-save
description: "OpenRegister saveObjects() cost 757ms PER ROW because its create-vs-update probe called MagicMapper::find() without register/schema, scanning every magic table"
metadata:
  node_type: memory
  type: reference
  originSessionId: f99d909d-3dee-49ba-9cfc-922b431df8d3
  modified: 2026-08-13T19:56:19.750Z
  hub: or-gotchas
  visibility: public
---

`ObjectService::saveObjects()` — the "ultra fast bulk save" — was **~40× SLOWER
per row than the `saveObject()` loop it exists to replace.** Measured 2026-08-13:
50 rows took 32,122ms bulk vs 797ms one-at-a-time.

Cause: `SaveObjects::applyBulkSafeguards()` calls
`resolveSafeguardActionForRow()` once per row to decide create-vs-update, and it
called `MagicMapper::find(identifier: $uuid)` **without register or schema**.
Without both, `find()` falls through to `findAcrossAllMagicTables()` — an
instance-wide union over every magic table there is. **757 ms per row**, scaling
with how many tables the instance has rather than with the batch.

Fix: pass the row's register AND schema (both, or it still takes the unbounded
branch). 50 rows: **32,122ms → 122ms (263×)**. At 5,000 rows the whole classify
phase is 48ms (creates) / 234ms (updates).

🔑 The bounded table is also the RIGHT place to ask: the probe decides
create-vs-update for a write going into that row's own table, and feeds the
appendOnly gate and the per-row permission check. A same-uuid object in ANOTHER
register does not make this an update, and checking permissions against it
judges the wrong record.

⚠️ Do NOT slim the probe to a `_uuid`/`_owner` projection —
`PermissionHandler::hasPermission()` evaluates conditional RBAC rules against
`$object->getObject()`, so the payload must be hydrated.

⚠️ `saveObjects()` had **no audit flag** — the bulk path always wrote audit rows
where the single path's `silent` skipped them, so switching a caller to bulk
silently re-enabled auditing. Added `_audit` (defaults true).

Diagnosis method that worked: per-phase timings in the result
(`performance.safeguardsMs` / `prepareMs`, `chunkStatistics[].phaseMs`). The
whole cost sat in ONE of five phases — 15,143ms of 15,187ms — and the actual
insert was 19ms for 20 rows.
