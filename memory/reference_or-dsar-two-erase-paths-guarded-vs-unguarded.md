---
name: or-dsar-two-erase-paths-guarded-vs-unguarded
description: "OpenRegister has TWO public AVG-erase entry points with opposite safety: DsarService::eraseObjectsForSubject is UNGUARDED (ignores legal holds/retention); Gdpr\\DataSubjectRequestService::erase is GUARDED. Consume the guarded one; don't reinvent the guard."
metadata:
  node_type: memory
  type: reference
  originSessionId: 5aa98086-5c1a-4108-a68a-f4c080302f3c
  hub: or-gotchas
  visibility: public
---

🔥 **OpenRegister ships TWO public AVG data-subject ERASE paths with OPPOSITE safety semantics.** Verified against the live 8080 openregister source 2026-07-17.

- `OCA\OpenRegister\Service\DsarService::eraseObjectsForSubject(subject, ?type, dryRun)` (`DsarService.php:274-365`) — **UNGUARDED**. `setDeleted` + `objectMapper->update`, ZERO `legalHold`/`validateNotImmutable`/`archiefactiedatum` checks (grep = 0 hits). Routed `POST /api/avg/vergetelheid` via `DsarController:221`. Also exposes `findObjectsForSubject` (:186) and `rectifyObjectForSubject` (:451).
- `OCA\OpenRegister\Service\Gdpr\DataSubjectRequestService::erase()` (`:236`) — **GUARDED**. `retentionGuard()` (:527-540) refuses when `RetentionService::hasActiveLegalHold()` (true) OR `validateNotImmutable()` returns non-null (archiefstatus ∈ {vernietigd, overgebracht}).

**The trap**: a leaf app that resolves `DsarService` (the obvious name) gets the unguarded one and will feel compelled to reinvent a retention guard on top. hrmq did exactly this — `AvgDsrService.php:542` resolved `DsarService`, then bolted on a bespoke `AvgDsrRetentionClassifier` + a `retainedUntil` field + an AWR-7yr formula, all of which **duplicate OR's own `retention.archiefactiedatum` + `legalHold`**. Fix = consume `Gdpr\DataSubjectRequestService::erase()` and delete the reinvention (hrmq #99, openregister#475).

**Retention state lives on the persisted `retention` block** (`ObjectEntity.php:288`, `addType('retention','json'):713`): `archiefstatus`, `archiefactiedatum` (disposition/CEILING date), `legalHold`. `RetentionService::applyArchivalMetadata()` (:137, called from `SaveObject.php:3300`) computes archiefactiedatum from the SCHEMA's archival config on every save. `RetentionService::placeLegalHold($obj,$reason)` (:478) / `releaseLegalHold` (:510) / `hasActiveLegalHold` (:557) — a **legalHold is the strongest undeletable guarantee** (the guarded erase checks it directly). See [[or-ships-records-management-consume-not-rebuild]] for the naming trap (`_retention` transient view ≠ persisted `retention`).

**Known OR gaps (openregister#475)**: (1) the two-path split itself; (2) `retentionGuard` is NOT `archiefactiedatum`-DATE-aware — it blocks on a legalHold + immutable status but an object still inside its bewaartermijn (future archiefactiedatum) is NOT protected unless a hold was separately placed → so for a date-based floor, place a legalHold OR keep a date check that reads OR's `retention.archiefactiedatum` (never a bespoke field); (3) `AvgRetentionService::erasePastRetention` (:311) ignores legal holds, unlike `Gdpr\Retention\RetentionSweepService` (:171/175).

**Immutability / reproducibility**: OR has NO snapshot/version store — `ObjectEntity::$version` (:183) is a string counter; full prior state is only replayable from the audit `changed` diffs (`AuditTrailMapper.php:462`, `{old,new}`; CREATE row = full payload), no `reconstructStateAt()` API. So a RESOLVED DTO (hrmq's `CalculationInput` — tariffs derived from packs, not stored on the source objects) genuinely cannot be re-derived from OR history and legitimately needs its own persisted snapshot — but SEAL it via `AuditHashService::sealRow`/`verifyChain` (global SHA-256 chain, `AuditHashService.php:157/218`), don't roll your own chain. **NC file locking (`ILockManager`/`files_lock`) is the WRONG layer for retained-document immutability** — it's time-bounded (getTimeout in seconds), collaborative, no disposition date; retained-doc immutability is an OR object-level legalHold on the `GeneratedDocument`, with the file following the object. Related: [[orphaned-capability-defect-class]], [[or-saveobject-put-semantic-nulls-omitted]].
