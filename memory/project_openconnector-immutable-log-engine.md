---
name: openconnector-immutable-log-engine
description: "OpenConnector post-cutover — *_log schemas are immutable but the engine create-then-updates them, causing 405 on every sync/job run"
metadata:
  node_type: memory
  type: project
  originSessionId: c702c6d9-f4d3-4a3d-9064-7f49ee97a46e
  hub: hub_programmes
  visibility: public
---

OpenConnector cutover (data moved to OpenRegister) left a conflict: all four `*_log` schemas (`synchronization_log`, `synchronization_contract_log`, `job_log`, `call_log`) were deliberately declared `immutable:true` + `appendOnly:true` + `x-openregister-archival` in `lib/Settings/openconnector_register.json` (spec `retrofit-2026-05-24-logs-and-statistics`, commit 5bf19f9d, 2026-05-20). But the engine (SynchronizationService, JobService, CallService) still **creates a log then UPDATEs it** to fill in results — OR rejects the update with **405 `SCHEMA_APPEND_ONLY`**. Symptom: every synchronization run, Newman's `POST /synchronizations/{id}/test`, and jobs fail with 405; the error surfaces because controller returns `$e->getCode()` (405) from the failed saveObject.

Sync-log update sites in SynchronizationService.php: 739, 950, 959, 1110. Contract-log update sites: 1701, 1778, 1823, 1870, 1930. The early create (1067/1086) exists only to get a UUID for contract-log linking (`synchronizationLogId = $log->getUuid()`).

**Decision (Ruben, 2026-05-26):** fix the ENGINE to write logs once (append), NOT relax the schemas — keeps immutable/archival logs spec-compliant. Approach: build each log fully in memory, persist ONCE; correlate contract-logs via a generated run-id field instead of the log's OR object id (OR does NOT honor a client-supplied uuid on create — it assigns its own id, uuid comes back null). Doing it via opsx (proper spec+tasks). Tracked alongside PR #991 (event_message UUID-field fix + expires `?->format('c')` fix — both verified, separate concern). See [[fleet-spec-coverage-zero]].
