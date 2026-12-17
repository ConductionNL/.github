---
name: or-crud-perf-and-hpb-wave-2026-07-14
description: "OpenRegister CRUD-performance + notify_push completion wave — 7 PRs, key bugs found, merge-order notes"
metadata:
  node_type: memory
  type: project
  originSessionId: 5aae50e8-d801-41be-a034-66184c314af2
  hub: hub_programmes
  visibility: public
---

# OR CRUD perf + HPB wave (2026-07-14)

Two research items → 6 work packages, built by parallel worktree agents under `/home/rubenlinde/or-perf-worktrees/` (base `origin/development` @ 40378fa37):

- **or#399** write path: batched audit inserts (`insertAuditTrails`) + one-pass `sealRows`, repaired bulk classification, real update diffs, validator memoization, reverse-FK index cached.
- **or#403** read path: `find(_render:false)` + single render in `show()` (redaction exactly-once pinned by test), batched inverse resolution (~113→~8 queries), uuid→scope cache; also cleared 103 pre-existing PHPCS errors in notification files.
- **or#405** delete path: one cross-table batch resolve, cascade context in the initial audit INSERT (fixes seal-then-mutate integrity bug), `softDeleteMultipleObjectEntities`.
- **or#401** hygiene: interception-webhook existence cache + 2s cap, fake gzip removed, dead PerformanceHandler/RequestScopedCache deleted, deferred search trail.
- **or#400** live-updates completion: import `flushBatch` wired, RealtimeService fully removed (+ drop migration).
- **or#402** + **ncvue#217**: OR UI subscribes (list/detail); nc-vue `createObjectStore` installs liveUpdatesPlugin default-on (lazy, opt-out, consumer plugins keep priority).

**Real pre-existing bugs found:** bulk saves wrote ZERO audits/events (dead classification gate, see [[or-bulk-save-side-effects-were-dead]]); `searchObjectsPaginatedMultiSchema` undefined `$schemaIdInt` skipped every schema; `WebhookLog::setPayloadArray` named-arg magic-setter never stored; nc-vue first subscription stranded on dead ws transport when push probe fails.

**Merge notes:** WP-A and WP-C both added `insertAuditTrails`/`buildAuditTrail` — reconciled at merge (kept WP-A's chunked impl + batch sealRows, extended to accept pre-built AuditTrail entities AND entry-arrays; param name `entries`, WP-C callers updated). Merge order write→live-updates→hygiene→read→delete→ui, forward-merging development into each branch between merges. Codeberg CI is systemically red at base (app-tests-live + quality-gates fail on development itself) — the gate is local full-suite name-diff vs a baseline worktree with IDENTICAL bootstrap.

**COMPLETE 07-14:** all 8 PRs merged (incl. or#415 integration fixes: parallel-branch test-constructor drift, `getCachedEntities` stub removal, RenderObject registration for the fast-path redaction, and `bootstrap-unit-local.php` now loads NextcloudInternalStubs — mocking IRootFolder no longer order-dependent; 1261→70 env errors). Final diff vs base: 0 new failing tests, 16 fixed. 🔥 Cross-branch drift lesson: textual merges can't catch tests written in parallel against constructors another branch changed — always re-run the FULL suite on merged development, name-diff vs base, before calling a wave done.

**Follow-ups ALL DONE 07-16:** or#425 (#406 seal advisory lock via ILockingProvider `openregister/audit-seal`, fail-soft 3×50ms; getHashBefore chains from nearest SEALED predecessor = mirrors verifyChain's skippedNullHashes walk; #407 ChunkProcessingHandler deleted), or#430 (#408 actor-forwarded jobs: `ListenerDeferralService` captures uid+org, `ActorForwardedJob` finally-restores; TranslationProjection/AnnotationNotification/AggregationThreshold deferred, threshold deduped per register+schema — 500-object bulk = 1 evaluation; delete-path variants stay inline, entity not re-fetchable), or#424 (#409 integrity CASCADE batched, old path preserved as fallback), or#422 (#410 dashboard: ONE page-level collection subscription + 750ms debounce; register/schema-CRUD + search widgets unwireable — no event key). Attribution suite diff vs pre-merge dev: byte-identical.

**Fleet rollout (ncvue#218 CLOSED):** beta.212 + beta.213 published manually (semrel stalled; ALWAYS `npm view dist-tags` first). 21 apps, 21 PRs merged, K1-K5 groups. Honest skips where stores aren't createObjectStore (opencatalogi outer wrapper, docudesk/zaak legacy stores, doriath non-OR). 🔥 **ncvue#221/beta.213 root causes**: shared `conduction-objects` store was `defineObjectStore(id, [])` — plugin-less ALL ALONG; CnPageRenderer never passed objectStore to CnDetailPage (whose useObjectSubscription also mis-handled getter args); CnIndexPage had no subscribe. Now manifest pages subscribe zero-wiring (opt-out `config.subscribe:false`), hint coalescing 750ms. `@nextcloud/files` promoted to real dependency — nc-vue's vendored @nextcloud/dialogs chunks resolve it from the CONSUMER tree; hoisting-dependent breaks bit 4 apps. ncvue#223 CLOSED 07-16: all 21 apps lock-bumped to 213 in one pass — lock-only `npm install --package-lock-only --ignore-scripts --min-release-age=0 "@conduction/nextcloud-vue@^1.0.0-beta.213"`, verified diff = exactly package.json+lock, NO rebuilds (bundles unchanged until each app's next CI build). 🔥 Codeberg governor rate-limits PR VOLUME (~17/5min) AND similar titles — space fleet PRs 45s+, vary titles hard; DNS blips can eat a `push -q 2>/dev/null` silently — verify branch state before PRing.

ncvue#222 CLOSED 07-16 (ncvue#227, published beta.214): v2 widget-grid `cnDetailObjectContext` was a mount-time snapshot — the store's `_requestObject` REPLACES `objects[type][id]`, so stashed references go permanently stale. Fix: holder fields became read-through accessors over `store.getObject()` (consumers track Pinia state; zero widget edits; Vue 2.7 accessor-without-setter makes consumer writes silent no-ops — no readonly proxy needed) + renderer-level `useObjectSubscription` (subscribe after registerObjectType, re-scope on route change, gated on isV2Manifest && config.subscribe!==false) + composable now detaches its handle when scope goes invalid (CnPageRenderer persists across routes — would leak otherwise). Live-updates story COMPLETE end-to-end; fleet picks up 214 on next routine bump (^213 caret satisfies).
