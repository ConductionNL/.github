---
name: or-bulk-save-side-effects-were-dead
description: OR bulk saves wrote zero audits/events for months — classification gated on keys the mapper never returns; plus listener-deferral and seal-order lessons
metadata:
  node_type: memory
  type: reference
  originSessionId: 5aae50e8-d801-41be-a034-66184c314af2
  hub: or-gotchas
  visibility: public
---

Three write-path lessons from the 2026-07-14 perf wave ([[or-crud-perf-and-hpb-wave-2026-07-14]]):

1. **Bulk-save side effects were dead code in production** (fixed or#399): `SaveObjects::buildChunkResults()` gated on `isset($firstItem['created'], $firstItem['updated'])` but MagicMapper returns raw rows with `_created`/`_updated` + `object_status` — so every bulk save persisted rows yet returned `saved_count: 0` and wrote ZERO audit rows, dispatched ZERO events (live-verified). Same orphaned-capability class as gates 56/57: suite green because tests fed the shape the code expected, not the shape the mapper returns. **Check the receiver's real return shape, then live-probe one call.**

2. **Don't assume save listeners are deferrable**: OR's ~15 object-event listeners all turned out session-entangled — `-ing` listeners mutate the payload PRE-save (Calculation, QualityScore, Survivorship); others resolve actor/RBAC from `IUserSession` (TranslationProjection, SourceRecordChange, ObjectCleanup targets the current user's calendar/addressbook). Moving any to a QueuedJob misattributes actors or misses RBAC scope. Prerequisite: actor-forwarding contract (or#408). Full classification table in `openspec/changes/optimize-write-path-performance/design.md`.

3. **Never mutate an audit row after hash-sealing** (fixed or#405): delete-cascade context was attached via UPDATE after the ADR-003 seal → those rows could never re-verify. Fold context into the row BEFORE the single INSERT. Related: concurrent seal races give FALSE tamper alarms (or#406).
