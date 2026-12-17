---
name: openconnector-market-gap-wave-2026-07-14
description: OpenConnector market-gap wave — research done + 7 ff specs merged (PR
metadata:
  node_type: memory
  type: project
  originSessionId: 27b55785-e81b-453f-b873-fb9c80fa1feb
  hub: hub_programmes
  visibility: public
---

# OpenConnector market-gap wave (started 2026-07-14)

## ✅ LIVE VERIFICATION (07-16) — isolated NC34+postgres, 2 real bugs found+fixed+MERGED
Built an ISOLATED verify instance (NEVER deploy to shared `nextcloud`/8080 — its openconnector path is INSIDE openregister's repo `.git/modules/openregister`, www-data-owned, 66 dirty files from another agent). Pattern: fresh worktree → **copy** (`.git` stripped) → bind-mount the COPY (never a git tree; the image entrypoint `rsync --delete` writes THROUGH mounts and WIPED my copy once). Own postgres container + `oc-verify-html` volume, port 8091. 🔥 **custom_apps ONLY** — mounting into `apps/` breaks entrypoint rsync (Device busy). 🔥 two-phase: init volume w/o app mounts, then recreate w/ mounts (else rsync deletes). `--ignore-platform-req=ext-gd` for OR composer.
- ✅ All 10 new schemas import into real postgres; new endpoints 200 (approvals/sync-dead-letter/environments); object CRUD is OR's `/apps/openregister/api/objects/<reg>/<schema>` not ocon's.
- 🔴🔴 **REAL FLEET BUG — OR AppHost provider escape-hatch DEAD** (openregister PR #455 MERGED): `ProviderMetricSource`+`HealthCheckExecutor` resolved `IMetricsProvider::<appId>` alias from OR's OWN container; NC app containers are ISOLATED → `has()` always false → `return []` SILENTLY. **Every app's provider-computed metrics+health emitted NOTHING** (circuit_breaker_state, api_product_errors/latency = 0 samples live; 33/3/9 after fix). Unit tests instantiate the provider directly → never caught it. Same root cause+fix as MCP #390: resolve via `\OC::$server->getRegisteredAppContainer($appId)`, fail-soft.
- 🔴 **SPA dead on clean/custom_apps install** (openconnector PR #231 MERGED): base `@nextcloud/webpack-vue-config` bakes publicPath `/apps/<app>/js/`; NC serves+injects main from `/custom_apps/<app>/js/` → lazy chunks 404→text/html→"MIME not executable"→SPA never boots. Fix: `src/publicpath.js` sets `__webpack_public_path__ = OC.appswebroots.openconnector + '/js/'` at runtime (imported FIRST). `output.publicPath='auto'` did NOT work (runtime `.p=""`). 🔑 NC per-file `?v=` cachebuster is stable per-install → bump app version + `occ upgrade` to force browser refetch.
- ✅ **UI verified live**: after publicPath fix, SPA boots; nav shows Catalog/Environments/Flows/Traces/Approvals/Sync-dead-letters; Flows page renders seeded flow; Traces = correct empty-state (type:logs). Screenshots in session scratchpad.
- Verify instance LEFT UP for user: `oc-verify-nc`+`oc-verify-db` on :8091 (admin/admin123456).

## ✅ TRANCHE 2 COMPLETE (07-15/16) — 26 changes MERGED, backlog drained
**All 8 net-new competitive features BUILT+MERGED**: flow-workflowengine #200, cdc-incremental-sync #201, environments-and-promotion #202, notificaties-api-subscriber #203, nextcloud-forms-connector #204, api-product-gateway #205, visual-flow-orchestration #209, execution-trace-observability #216 (specs #198). Suite 1407→**1669 green**. 81 canonical specs. Remaining unarchived = only meta/cleanup (beta-surface-alignment, e2e-traceability, category-scaffolding, notifications, a11y, dead-deps, logindex, ris-investigation, portal-idp-broker-config stub).
- 🔴 **execution-trace found a LIVE DEAD FEATURE**: `processSyncRule()` called `getSourceConfig()` on an OR ObjectEntity (no such attr, no `__call`) → BadFunctionCallException swallowed by `processRules()` catch → generic 500. **Every `synchronization` rule on an endpoint was dead, cause hidden.** Fake-drift again (stub ObjectEntity missing `name` made it untestable). Orphaned-capability class.
- 🔥 **Integration decision I made**: added `flow` to `DRY_RUN_SUPPRESSED_RULE_TYPES` — it triggers a real FlowRunnerService::run() with no dry-run forward, so a traced replay would fire a live flow. Only resolvable once visual-flow+execution-trace were both merged; agents can't see cross-branch gaps — **the coordinator must**.
- 🔥 **Constructor arg-order is THE merge hazard** when N agents add ctor params to the same hot service (EventService/EndpointService got flowRunnerService REQUIRED + nullable trace/mapping/forms). Rule: required params BEFORE nullable-defaulted; then fix EVERY positional test construction site (ArgumentCountError/TypeError only surface at merge). Hit it 4×.
- 🔥 **REQ-number collisions across parallel agents**: sync-engine 016→020, events-cloudevents 010→012, rule-pipeline 009→010/011. Tell each agent to check current dev + renumber above highest.

## TRANCHE 2 (07-15) — user said "8 was too few, expected dozens"; expanded backlog
Real backlog ≈30: 8 tranche-1 (done) + ~22 already-spec'd-but-UNARCHIVED changes + ~8 net-new competitive. 🔑 **Most "unbuilt" changes were already IMPLEMENTED in prior sessions but never `openspec archive`d** (seeds, bulk-gzip #105, post-body #105, markdown-html #113/#116, DSO, notifications, part of apphost) — agents just close the spec loop (sync delta to canonical + repoint @spec anchors + fix pre-existing lint) → merges fast/docs-only.
- Wave 2A MERGED: connector-seeds #182, bulk-gzip #183, lti-tool-provider #184, dso-pki #185, source-broker-credentials #186, mcp-adoption #187.
- Wave 2B MERGED: post-body-pagination #192, markdown-html #193, portal-idp-broker #194 (SPEC-ONLY, gated on human D1-D5), adopt-apphost #197. adopt-live-updates-ui pending.
- Wave 3 (net-new, specs being written then build): visual-flow-orchestration, execution-trace-observability, environments-and-promotion, api-product-gateway, flow-workflowengine-integration, cdc-incremental-sync, notificaties-api-subscriber, nextcloud-forms-connector. Worktree /home/rubenlinde/oc-tranche2b/wave3-specs, branch wip/wave3-specs. Context briefs in each change dir.
- 🔥 MCP dialect (`x-openregister-mcp`) goes at SCHEMA ROOT not under `configuration` (matches live seed/notifications/archival dialects); design.md's `configuration[...]` phrasing was wrong. 8 read-only schemas (search/get), source/consumer EXCLUDED.
- 🔥 Repo VERY active in parallel (other sessions: Cardfeed, consumer-apikey-enforcement, iwmo/dso/zgw) — dev moved 13+ commits mid-wave; ALWAYS re-merge dev before final PR; phpunit baseline climbs (1407→1447+).
- Worktrees: /home/rubenlinde/oc-tranche2/<change> (2A), /home/rubenlinde/oc-tranche2b/<change> (2B+specs). Session limits hit repeatedly (reset ~16:50) — resume or finish inline (archive/tick/push is deterministic, do it myself).

## TRANCHE 1 goal
Goal: deep research on OpenConnector market position → log to specter DB → 7 ff specs → sonnet apply/verify/archive → admin-merge to development. Canonical repo: **codeberg.org/Conduction/openconnector** (GitHub ConductionNL/openconnector is ARCHIVED read-only — issues there are historical only; new issues go to Codeberg).

## Done
- Research: capability map, user wishes, NC ecosystem, competitor deep-research (25 verified claims) — reports in session scratchpad `oc-research/`.
- Specter DB: 30 insights for app_id='openconnector' (ids 1244–1267), competitors linked (Windmill, Activepieces, Node-RED, Airbyte 1482, Frank!Framework 1483, Make).
- Deferred issues on Codeberg: #153 FSC transport, #154 execution-trace observability, #155 environments/promotion, #156 Kafka+BRP notifications.
- Specs merged to development via PR #158 (squash a893ac10, admin force_merge): sync-safety-guardrails, retry-and-circuit-breaker-policies, secret-hygiene, nextcloud-event-hub, hitl-approval-rule-action, connector-catalog-ui, tables-bridge. All strict-valid; REQ-009..015 reconciled on synchronization-engine (bulk-gzip has 006, markdown-html 007).

## ✅ COMPLETE — all 7 MERGED to development (+ FSC bonus)
- secret-hygiene #164, sync-safety-guardrails #166, connector-catalog-ui #167, retry-and-circuit-breaker-policies #170, tables-bridge #171, nextcloud-event-hub #178, hitl-approval-rule-action #181. Bonus fsc-connectivity #172 (deferred issue #153, built by a parallel session). All archived on development (2026-07-14/15 prefixes).
- Deferred remainder still open as Codeberg issues #154 (execution-trace observability), #155 (environments/promotion), #156 (Kafka async + BRP notifications). #153 FSC = DONE.

## 🔑 Mechanics that worked
- Sonnet build agents apply tasks.md → verify → `openspec archive -y` → push wip/<change>; coordinator merges origin/development in, resolves conflicts, re-runs phpunit, opens Codeberg PR, admin-merges (`POST /pulls/<n>/merge` `{"Do":"squash","force_merge":true}`, ~/.codeberg-token). Codeberg merge sometimes 405s / mergeable=False right after push — poll mergeable then retry; if branch is behind, re-merge dev in first.
- 🔥 **Build "compiled with N errors" was ENVIRONMENTAL**: default webpack aliases `@nextcloud/vue`→ shared sibling `../nextcloud-vue/src` (symlink to apps-extra/nextcloud-vue) when it exists (`USE_LOCAL_LIB !== 'false'`); that shared checkout was mid `@nextcloud/dialogs` v6 migration (imports `spawnDialog`/`style.css` v3.2.0 lacks). CI builds against the PUBLISHED package → build the CI-equivalent way: **`USE_LOCAL_LIB=false NODE_ENV=production npm run build`**. Not your code.
- 🔥 **Parallel merge collisions**: REQ-DLR-007 collided (retry took 007-012 for sync-item DLQ, event-hub's provenance req renumbered → REQ-DLR-013, code @spec refs updated); synchronization-engine REQ-006 collided across 4 changes → renumbered 009-015. **Constructor arg-order**: hitl added `approvalService` (REQUIRED) + tables added `?tablesSyncAdapter=null`; every SUT construction site must pass approvalService or ArgumentCountError (retry's SynchronizationItemIsolationTest was under-provisioned post-merge — added the mock).
- ⚠️ Agents die repeatedly at account session/spend limits mid-final-step (tick/archive/push) — a fresh Agent finalizer ("verify+tick+archive+push, don't merge") is more reliable than resume-across-process-cycle. Build worktrees leave root-owned vendor/ (docker uid) — can't rm as user; harmless.
- Repo has HEAVY parallel activity (other sessions: FSC, ZGW, DSO, IWMO, kiss-kcc, open-formulieren, outbound-webhooks) — development moved 30+ commits during the wave; always re-merge dev before final PR.

## Environment facts
- PHP tests: local php is 8.2, app needs ^8.3 → use docker image `oc-phpunit-83:local` (`docker run --rm -v <wt>:/app -w /app oc-phpunit-83:local ...`). node 22/npm 11 local OK.
- openspec CLI 1.2.0, schema `conduction`, artifacts: proposal→contract/design/discovery→specs→migration→tasks→test-plan; applyRequires=[tasks]. Validator quirks: requirement header must be `### Requirement: <name> (REQ-NNN)`; SHALL/MUST must be on the FIRST physical line of the requirement body.
- ActionAuthService (ADR-023) EXISTS at HEAD (lib/Service/ActionAuthService.php, lib/actions.seed.json, 38 actions `<entity>.<verb>`); two sonnet spec agents independently missed it — always grep lib/Service before believing "doesn't exist".
- HEAD-verified: #1005/#1006 (cron isolation) already fixed; CallLog redaction (8b6d6a27) + temp-file 0600 (b0a5ef8a) already fixed; #1016 duplicate-contracts not reproducible statically; dry-run sync DELETES real objects today (deleteInvalidObjects has no isTest param).
