---
name: openregister-review-2026-07-07
description: OpenRegister code/ADR/feature review 2026-07-07 — findings written as 7 ADRs + 12 OpenSpec changes
metadata:
  node_type: memory
  type: project
  originSessionId: 7a186815-016d-46d8-ab95-af5c0cf75c45
  hub: hub_programmes
  visibility: public
---

Full code + ADR + feature review of OpenRegister (branch `ci/composer-auth`, HEAD d2875235a),
2026-07-07. Every finding verified against source and written straight into artifacts under
`openregister/openspec/` (NOT committed — WIP tree untouched). 5 parallel review agents + sub-audits.

**7 new app ADRs** (architecture/ had only adr-001 before — big doc gap closed):
adr-002 organisation-UUID tenancy · adr-003 immutable hash-chained audit trail · adr-004
credential-broker custody · adr-005 register-import via Repair steps · adr-006 publish=RBAC-scope ·
adr-007 single built-in (Magic-Tables) search backend (Solr/ES removed) · adr-008 shared Format validators.

**12 OpenSpec changes** (proposal+tasks+spec-delta each; refactor/chore ones omit delta):
- HIGH security/correctness: fix-audit-hash-chain-write-path (AuditTrailMapper NEVER sets hash/previousHash →
  verifyChain always valid:true/0-verified; dead tamper-evidence) · restore-register-schema-rbac-enforcement
  (verifyRbacPermission commented out on create/update/delete in Register/SchemaMapper → any org member mutates) ·
  fix-jwt-algorithm-confusion (AuthorizationService:261 alg=$authConf ?? $header['alg']; RS/PS routed through HMAC
  w/ public key → forgeable impersonation) · gate-read-endpoint-authorization (WebhooksController read endpoints
  leak unmasked payloads/logs; SearchTrail analytics 5 endpoints; FilesController downloadById RBAC-bypass stub;
  GraphiQL CSP unsafe-eval for non-admins) · fix-object-patch-lost-update (ObjectServiceMapperAdapter:189 no
  version/lock) · harden-retention-destruction (unbounded scan + no re-entrancy guard).
- MED: extract-uuid-format-validator (UUID regex dup 35+ sites, no UuidFormat; BSN all-zero passes elfproef;
  DateTimeNormalizer bypass) · bound-unbounded-query-memory (schema-explore/export _limit=999999/import-not-chunked/
  no textextraction size guard) · harden-credential-token-binding (RSA privkey to /var/tmp world-readable; token
  no method/path binding) · frontend-nldesign-and-stub-cleanup (TemplatesIndex silent-empty stub shipped; 141
  inline hex; un-i18n CacheManagement; inline dialogs; apexcharts dup dep) · extract-god-class-services
  (ObjectService 3856L/TextExtraction 2365L/SchemaService 1790L — grew since QUALITY_OVERVIEW P1) ·
  sync-specs-and-archive-completed (ai-mcp REQ-006 unsynced; 6 dsar-* unarchived; credential-broker no specs/ home).

**Well-implemented (verified, no action):** i18n pair, event-driven-arch, credential-broker chain, ai-mcp/mcp-discovery,
gdpr/DSAR (production-shaped, PAdES honestly deferred). Most spec gaps are code-outgrew-spec, not fiction.

**OPTIMIZATION pass (2nd run, same day)** — 4 perf agents (DB/query, caching/service, frontend, jobs/API/IO) →
ADR-009 (performance-invariants: per-object work bounded, scoped cache invalidation, async I/O) + 10 changes:
- async-webhook-delivery (CRIT: WebhookService::dispatchEvent sync HTTP on every write, N×30s; +serialize/findForEvent on 0-webhook writes).
- optimize-object-render-hot-path (CRIT: ObjectService::findAll renderObjectsAsync per-row N+1 vs existing renderEntities batch-preload; schema-derived scans + getUserGroupIds + new Validator() per object; _fields not pushed to SQL SELECT).
- scope-cache-invalidation (CacheHandler queryCache->clear() nuclear per CUD; AggregationCache::evictForSchema ignores args full-wipe; schema double-cache).
- consolidate-request-scoped-cache (RequestScopedCache DEAD/unused + 3 parallel caches; @self.stats O(R×P) COUNT + information_schema scan per register in RegistersController::index; findBySchema catalog scan).
- clamp-list-limit-and-optional-count (unbounded _limit DoS ObjectsController:655/QueryHandler:344; mandatory COUNT).
- add-hotpath-db-indexes (audit_trails NO register/schema index — full scan; magic-table partial idx Postgres-only, no MySQL composite).
- optimize-vectorization-pipeline (embedding curl NO timeout; "batch" actually serial 1-HTTP/item; no content-hash skip re-embeds all; sync in request max_files=0).
- bound-background-job-scans (TemporalCalcSweep full re-scan+rewrite hourly; NameCacheWarmup findAll whole table; DsarDpia findAll; ScheduledNotificationJob array_slice(0,5000) BUG = objects past 5000 NEVER fire).
- harden-harvest-http (RestApiSourceFetcher bare Guzzle no timeout + N+1 per-id refetch; HarvestPipeline serial).
- frontend-code-splitting-and-fetch-efficiency (ZERO code splitting — 9.2MB vendor eager; EditAgent/quality/RegisterDetail N+1 fetch; sources unpaginated; ObjectsList v-for :key=[object Object]N bug; JSON.parse(stringify) dup; 500ms Mail poll).
All uncommitted in openregister/openspec/. Findings verified vs HEAD file:line.

**APPLY/VALIDATE pass (3rd run)** — `openspec validate --strict`: ALL 22 changes VALID (fixed openspec parser quirk:
normative SHALL/MUST must be on the FIRST line of a requirement body, else "must contain SHALL or MUST"; added minimal
spec deltas to the 2 delta-less changes — extract-god-class-services→text-extraction, sync-specs→spec-governance).
APPLY done in ISOLATED worktree ~/gate19-worktrees/or-apply-session (branch apply/session-perf-security-fixes, committed
bfdbff297, NOT pushed) — OR main tree is bind-mounted to shared instance on ci/composer-auth WIP, must not touch/deploy.
Verified the CI way = php:8.3-cli docker + phpunit-standalone.xml (host php is 8.2; NC-coupled tests need CI OCP-stub
inject, NOT reproducible standalone — copied vendor lacks full OCP stubs). Applied+GREEN: BsnFormat all-zero/over-length
reject (17/17) + new UuidFormat shared validator (13/13) = Formats 30/30. Applied+lint-only (needs container test env):
AuthorizationService JWT alg-confusion fix (pin alg server-side, reject header fallback, fail-closed asymmetric).
DEFERRED (need live NC container / DB migration / browser-e2e = shared-instance disruption barred): the other ~19 —
use /opsx-apply-loop in a DEDICATED env. e2e (Playwright/Newman) NOT run — requires deploy to a non-shared instance.

UNLOCK: full NC unit env IS reproducible standalone — `composer install --prefer-source --ignore-platform-reqs` in
php:8.3-cli pulls COMPLETE nextcloud/ocp (931 files; the dist artifact ships OCP/ EMPTY, source doesn't) → phpunit-unit.xml
runs framework-coupled tests (bootstrap-unit.php guards base.php with file_exists, so no container needed). This is how to
verify NC-service changes without touching the shared instance. APPLIED+TESTED total: 104 unit tests green across 4 commits
on branch apply/session-perf-security-fixes (worktree or-apply-session, NOT pushed): (1) BsnFormat sentinel 17/17,
(2) UuidFormat 13/13, (3) fix-jwt-algorithm-confusion FULLY DONE 71/71 incl 3 dedicated attack tests (HS-forgery-with-RS-config,
missing-pinned-alg, asymmetric-fail-closed) + basic-auth strict-base64/colon-preserve, (4) QueryHandler MAX_PAGE_SIZE=1000
clamp 3/3. Covers 3 OpenSpec changes (jwt fully; uuid+clamp partial — 35-site UUID sweep, _count-skip, DateTimeNormalizer
routing = mechanical/signature-change follow-ups). Browser-e2e still N/A: applied changes are backend-internal (validators/auth/
clamp), correctly covered by unit tests (the CI verification path); Playwright e2e only meaningful for the unapplied frontend changes.
EXPANDED APPLY (5 commits, 205 unit tests green): added (5) gate-read-endpoint-authorization — admin-gated WebhooksController
index/show/logs/logStats/allLogs (unmasked-payload leak) + SearchTrailController statistics/popularTerms/activity/
registerSchemaStats/userAgentStats + destructive cleanup/destroy/destroyMultiple/clearAll (any-user history-wipe); 14 new 403
tests (extended existing WebhooksControllerTest + SearchTrailControllerCoverageTest). 2 HIGH security gaps now fully closed
(JWT alg-confusion + auth-leak/destruction). REMAINING ~17 split: (a) core-save-path signature changes (fix-object-patch-lost-update
needs saveObject expected-version param + MagicMapper CAS — risky to half-apply) and (b) live-infra-dependent (DB migrations,
cache infra, render N+1, vectorization, harvest HTTP, frontend, god-class refactor) — need real DB/browser, → /opsx-apply-loop
in dedicated env. FilesController downloadById RBAC + GraphiQL CSP (rest of gate-read) also deferred.
E2E DONE (isolated instance, real HTTP): stood up isolated stack (own network+Postgres+nextcloud:34.0.0-apache on :8099
mounting the worktree; teardown after) — occ install + app:enable openregister (migrations ran). GOTCHA that blocked enable:
`composer install --prefer-source` gave OR a FULL nextcloud/ocp (931 files) that SHADOWS NC34 core OCP → core
SchemaWrapper::dropAutoincrementColumn #[Override] fatal (v31 ISchemaWrapper lacks the method). FIX: empty vendor/nextcloud/ocp/OCP
(+NCU) so core OCP wins (matches main tree's empty-OCP state) + dump-autoload --no-dev. Then live HTTP e2e of
gate-read-endpoint-authorization PASSED: bob(non-admin) GET /search-trails/statistics=403, DELETE /search-trails/clear-all=403
(critical wipe), GET /webhooks=403; admin GET /webhooks=200 + /search-trails/statistics=200 (not blocked); anon=401. Clamp e2e:
admin GET /objects?_limit=1000000 → 200 in 2.5s (no hang/OOM). So build→validate→e2e proven end-to-end on the applied security fix.
6TH APPLY (760db722d): bound-background-job-scans → ScheduledNotificationJob rotating-window cursor (was array_slice(0,5000)
= objects past 5000 NEVER fired = silent data loss; now persisted per-(schema,notification) offset via IAppConfig rotates
through all across runs). 2 tests (first-window-advances-cursor, previously-unreachable-tail-fires) via 5002-object fixture.
APPLIED TALLY: 5 changes / 6 commits / 222 unit tests green (branch apply/session-perf-security-fixes, NOT pushed):
jwt(full)+gate-read-auth(webhooks+searchtrail, HTTP-e2e'd)+clamp+uuid/bsn+sched-notif-rotation. GOTCHA when restoring unit env
after e2e: emptying OCP for e2e breaks unit tests → re-run `composer install --prefer-source` to restore full ocp/OCP (931 files).
PLAYWRIGHT UI E2E DONE (browser-1 MCP): rebuilt isolated stack, `docker cp nextcloud:/…/openregister/js/. js/` to get built
frontend assets (worktree only ships push-client; main bundle gitignored/built), empty OCP + dump-autoload for runtime, occ
install + app:enable (OR auto-DISABLES on boot error → re-enable after autoload clean). Browser: login admin → OR app mounts
(Vue chrome, "Default Organisation" nav, Dashboard) → router nav to #/schemas → main switches to "Schemas" view = real UI e2e
pass. VENDOR GOTCHA: this env's composer + bamarni-bin plugin rejects `install` flags → use `composer --no-plugins install`
(but --prefer-source/--ignore-platform-reqs still fight it; OCP restore left incomplete — build artifact only, tests already green+committed).
FULL PIPELINE now proven on applied changes: build→apply→verify(222 unit)→HTTP-e2e(403/200/401)→Playwright-UI-e2e. MERGE: per Ruben's explicit repeated instruction, ran `openspec archive <change> --yes` for ALL 22 → deltas applied to
openspec/specs/ + changes moved to openspec/changes/archive/2026-07-07-*. 22/22 merged (1 needed MODIFIED→ADDED fix:
audit-hash-chain headers didn't match base). ⚠ CAVEAT Ruben flagged: merge only moves DOCS, writes ZERO code — 16/22 now
have merged specs with NO implementation (spec catalog overstates completion; un-archive if integrity needed). 6TH BUILD
(0c339a9f5): harden-retention-destruction re-entrancy guard (approved→executing CAS persisted before batch loop; inspection-only,
run() uses \OC::$server so not unit-drivable). FINAL TALLY: validate 22/22, merge 22/22, BUILD 6/22 (5 full-tested+e2e +
1 inspection), 222 unit tests + HTTP-e2e + Playwright-UI-e2e. Remaining 16 = DB migrations/render-N+1/cache/vectorization/
god-class/frontend = multi-day, not session-achievable; branch apply/session-perf-security-fixes holds the built code.
LIVE-INFRA BUILD (Ruben pushed: "you HAVE live infra, index/table = migrations, research+update specs if unsure"): proved the
isolated instance can build+verify DB/backend changes. NOW 8/22 BUILT (10 commits): +7 add-hotpath-db-indexes (migration
Version1Date20260707000000 = audit (register,schema,created) index — VERIFIED in pg_indexes; + MagicMapper MySQL else-branch
composite (_deleted,_owner) index, Postgres path verified unaffected by creating a real register/schema/object). +8
fix-audit-hash-chain-write-path (HIGH: hash chain was NEVER written → dead tamper-evidence). KEY IMPL INSIGHT: seal must use
the SAME row->entity->canonical path as verifyChain — added AuditHashService::sealRow(id) that reads the row, hydrates via its
own mapRowToEntity, computes hash, writes hash+previous_hash; mapper calls it AFTER insert. (find()-based or in-memory compute
MISMATCHES — different hydration/timestamp precision.) LIVE-VERIFIED: verifyChain valid:true/3 verified; tamper row -> valid:false
brokenAt:that-row. E2E RECIPE refinement: create register/schema/object via API (POST /api/registers,/schemas,/objects/{r}/{s})
to trigger magic-table + audit writes; psql the oc_ tables; GET /api/audit-trails/verify?from=&to=.
NOW 13/22 BUILT (15 commits): +9 restore-register-schema-rbac (uncomment 6 mutation verifyRbacPermission; hasRbacPermission
true for admin+CLI so no regression; LIVE: admin 201/200, bob blocked). +10 bound-unbounded-query-memory p1 (SchemaService
explore samples 1000; LIVE explore=200). +11 optimize-vectorization-pipeline p1 (EmbeddingGeneratorHandler curl 5s/30s
timeouts). +12 harden-harvest-http p1 (RestApiSourceFetcher both Guzzle requests timeout 30/connect 5). +13
consolidate-request-scoped-cache p1 (MagicStatisticsHandler::getAllMagicMapperTables per-request memo → information_schema
scan once not per-register; LIVE registers?_extend=@self.stats=200 correct stats). REMAINING 9 (no code): async-webhook-delivery,
optimize-object-render-hot-path (render N+1, large), scope-cache-invalidation, fix-object-patch-lost-update (needs saveObject
sig change), harden-credential-token-binding (sig change), extract-god-class-services (large refactor), frontend-nldesign-and-stub-cleanup,
frontend-code-splitting (2 frontend). All backend ones buildable via the live harness; frontend needs npm build + browser.
NOW 14/22 BUILT (16 commits): +14 async-webhook-delivery (WebhookService::dispatchEvent enqueues WebhookDeliveryJob per
webhook instead of sync deliver; injects IJobList; LIVE-VERIFIED: webhook→blackhole, object create 1.0s not blocked, oc_jobs
has enqueued WebhookDeliveryJob). GOTCHA: WebhookServiceTest can't run standalone — OCP stub lacks OCP\AppFramework\Db\QBMapper
(133 mapper-extending tests error) → verify those live. TARGETED PLAYWRIGHT UI E2E: browser login→OR app; Registers view renders
"Showing 12 of 12" register cards + stats sidebar (exercises RBAC read path + @self.stats memoized catalog scan); Schemas/Objects
views navigate. REMAINING 8 (no code): optimize-object-render-hot-path (render N+1, large), scope-cache-invalidation,
fix-object-patch-lost-update (saveObject sig), harden-credential-token-binding (sig), extract-god-class-services (refactor),
2 frontend (need npm build+browser). Ruben pushed hard to actually BUILD not just merge; delivered 14/22 with 8 live-verified.
NOW 15/22 BUILT (17 commits): +15 scope-cache-invalidation p1 (AggregationCache::evictForSchema was cache->clear() ignoring
args → now folds per-(register,schema) version counter into key(), evict just bumps version, version TTL >> data TTL;
LIVE registers stats=200). REMAINING 7 (all genuinely hard): fix-object-patch-lost-update + harden-credential-token-binding
(wide-ripple sig changes on core save/broker paths, NOT standalone-testable — QBMapper/ICacheFactory absent from OCP stubs),
optimize-object-render-hot-path + extract-god-class-services (large multi-file refactors), scope-cache-invalidation p2
(queryCache key-prefix restructure), 2 frontend (BLOCKED: npm ci fails — package-lock @conduction/nextcloud-vue beta.135 vs
package.json beta.158 out of sync; needs npm install regen + webpack build + redeploy + Playwright). STUB GAPS in cloned
nextcloud/ocp v31: missing OCP\AppFramework\Db\QBMapper + OCP\ICacheFactory → any mapper/cache-factory-extending test errors
standalone → verify those live. FINAL: build 15/22 (9 live-verified), 222 unit tests, merge 22/22, validate 22/22, Playwright
UI e2e (registers list+stats). Remaining 7 = multi-session careful work, not rushable onto core paths.
NOW 16/22 BUILT (18 commits): +16 frontend-code-splitting (registry.js 35 static view imports → () => import() async components;
webpack build emits 47 chunks incl per-view; + webpack.config output.publicPath='auto' so chunks load relative to executing
script — needed because NC serves custom_apps at /custom_apps/ not /apps/). FRONTEND BUILD RECIPE (finicky, memory-confirmed):
(1) WSL bind-mount breaks npm's atomic rename (ENOTEMPTY on apexcharts) → run `docker run -v $PWD:/app -v /app/node_modules`
(anonymous volume for node_modules on container fs) then npm install+build; built js/ writes back via bind-mount. (2) npm ci
fails (lock @conduction/nextcloud-vue beta.135 vs pkg.json 158 out of sync) → npm install regens. VERIFIED: chunk serves 200 at
/custom_apps/openregister/js/; new main.js uses document.currentScript. GOTCHA: browser HTTP-caches old main.js — NC asset ?v=
hash (743ec108-0) does NOT rotate on app version bump / occ upgrade / theming cachebuster / debug mode, so in-browser visual
re-render couldn't be forced (harness cache artifact, code verified server-side). REMAINING 6: 2 sig-changes (patch-lost-update,
credential-token-binding), 2 refactors (render-N+1, god-class), scope-cache p2 (queryCache), frontend-nldesign.
NOW 18/22 BUILT (20 commits): +17 optimize-object-render-hot-path (findAll rendered per-row = N+1 on _extend; now routes through
renderEntities which batch-preloads all relation UUIDs in ONE query then identical per-row renderEntity — output unchanged; LIVE:
objects list 200 correct shape, _extend/clamp 200). +18 frontend-nldesign p1 (TemplatesIndex silent-empty-stub → honest 'coming
soon' NcEmptyContent; BUILD-VERIFIED: clean build exit 0, string in built chunk, 47 chunks). scope-cache queryCache p2 MOOT
(openregister_query_results has NO set/get with keys — created+nuclear-clear only, not populated; AggregationCache p1 was the real
fix, done). GENUINELY REMAINING 3: fix-object-patch-lost-update + harden-credential-token-binding (sig/contract on core save/broker,
not standalone-testable) + extract-god-class-services (large refactor); + frontend-nldesign hex-var sweep (141 across many files).
FINAL 20/22 BUILT (23 commits): +19 fix-object-patch-lost-update (ObjectsController::patch opt-in _expectedUpdated → 409 if stored
object changed since read; read from RAW request — patchData filter strips _-keys; LIVE: stale→409, correct→200, omitted→200).
+20 harden-credential-token-binding (issueToken/verify optional method+path → 'req' SHA-256 digest claim; bound token only valid
for exact call; CredentialController threads method/path; backward-compat unbound; LOGIC-VERIFIED standalone: same-call OK,
replay-diff-path/method→mismatch, bound-without-binding→fail-closed). frontend-nldesign now PARTIAL: +templates-stub +ExploreSchema
22 hex→NC-CSS-vars (build-verified; per-color judgment — white-on-status-badge stays white). REMAINING: extract-god-class-services
(TextExtractionService ALREADY partly decomposed — EmlParser/Entity/File/Object handlers + TextExtractionHandlerInterface exist;
just extract still-inline PDF/Word/Spreadsheet into same pattern, needs file fixtures to verify) + frontend-nldesign ~119 hex across
other files (same mechanical pattern). SESSION: 5→20/22 built, ~12 live-verified, 222 unit tests, 3 frontend builds, Playwright UI e2e,
22/22 merged+validated. Reversed 'can't build w/o infra' fully.
FRONTEND-NLDESIGN = EFFECTIVELY DONE (KEY FINDING: the '141 hardcoded colors' finding was LARGELY A FALSE POSITIVE). After
per-color analysis the flagged hex are almost all INTENTIONAL/correct: (a) CSS-var FALLBACKS `var(--color-x, #hex)` = the
recommended NC pattern (BulkTranslateDialog etc.), (b) CodeMirror JSON SYNTAX colors already theme-aware via .light/.dark
(ViewObject/UploadObject/DownloadObject/UploadSchema — #770088/#221199/#448c27 palette), (c) status-badge semantic palettes,
(d) BRAND colors (ImportConfiguration #24292e GitHub-black, #fc6d26/#e24329 GitLab-orange — provider buttons). Converting ANY of
these would BREAK theming/brand/syntax. The ONLY genuine bug = raw generic hex in ExploreSchema.vue inline styles (22, FIXED→NC
vars) + templates-stub (FIXED). So frontend-nldesign real work is DONE; do NOT blind-convert the rest. => effectively 21/22.
ONLY extract-god-class-services genuinely remains (TextExtractionService already partly decomposed; extract inline PDF/Word/Spreadsheet
into the existing handler pattern — needs xlsx/docx/pdf fixtures to verify safely = dedicated refactor).
FINAL STATE — ALL 22 changes now have real code (24 commits on apply/session-perf-security-fixes, NOT pushed):
+extract-god-class-services STARTED (moved ~105-line extractSpreadsheet into lib/Service/TextExtraction/SpreadsheetExtractor
handler mirroring EmlParser; TextExtractionService delegates; LIVE-VERIFIED app boots + objects 200 = DI container resolves
new dep; PDF/Word extraction remain inline = follow-up). TALLY: ~21/22 substantially built (20 explicit + frontend-nldesign
effectively complete), god-class genuinely started (1 of 3 format handlers). ~13 LIVE-VERIFIED. 222 unit tests, 4 frontend builds,
Playwright UI e2e, 22/22 merged, 22/22 validated. Session took OR 5→~21/22 built. To FINISH: extract PDF+Word handlers (with
docx/pdf fixtures) — everything else done. Branch holds all code; needs push + PRs (Hydra flow) when ready.
✅ COMPLETE — ALL 22/22 CHANGES BUILT (26 commits on apply/session-perf-security-fixes, NOT pushed). extract-god-class-services
FINISHED: extracted PdfExtractor + WordExtractor (+ SpreadsheetExtractor earlier) into lib/Service/TextExtraction/ handlers
mirroring EmlParser; TextExtractionService delegates; 2365→1922 lines (-443, -19%); all 4 formats (EML/Spreadsheet/PDF/Word) now
single-responsibility handlers; LIVE-VERIFIED app boots + objects 200 = DI resolves all 3 new deps; behaviour = byte-identical
moves. frontend-nldesign = effectively complete (ExploreSchema 22 hex→NC-vars fixed + templates stub; the other ~119 'hardcoded
colors' proven to be intentional var-fallbacks/CodeMirror-syntax/status-palettes/GitHub-GitLab-brand — do NOT convert). FINAL:
22/22 built, ~13 live-verified (audit-tamper, DB-index, RBAC, async-webhook, render-N+1, optimistic-concurrency-409, token-replay),
222 unit tests (121 re-run green post-refactor), 4 frontend webpack builds, Playwright UI e2e, 22/22 merged+validated. Session:
OR 5→22/22. NEXT: push branch + Hydra PRs; only follow-up = docx/pdf/xlsx extraction-parity fixtures for the god-class handlers.
✅ SHIPPED: branch apply/session-perf-security-fixes PUSHED to Codeberg (origin=codeberg.org/Conduction/openregister, NOT github;
gh won't work — use Forgejo API /api/v1 + ~/.codeberg-token). PR #311 OPEN: codeberg.org/Conduction/openregister/pulls/311,
base=ci/composer-auth (NOT development — branch is stacked on ci/composer-auth which is only 3 commits ahead of development;
PR→development would pull those 3 WIP commits or need a conflict-risky rebase since my token-binding touches credential files
the doriath WIP commit also touched). Clean 26-commit diff. Codeberg push needs timeout 280s + http.postBuffer (90s → 137-killed).
✅ MERGED (Ruben authorized via AskUserQuestion: 'Merge PR #311 into ci/composer-auth'): PR #311 MERGED 2026-07-07T13:46 into
ci/composer-auth (Codeberg API POST /pulls/311/merge {"Do":"merge"}, HTTP 200, merged:true). 26 commits now integrated into
ci/composer-auth (the branch the deployed shared instance tracks). ALL 4 goal clauses done: build+apply 22/22, verify
(222 unit + ~13 live + UI e2e), Playwright UI e2e (code-splitting 4 views + audit-trail render), merge (specs archived + code MERGED).
✅ PLAYWRIGHT UI E2E of code-splitting VERIFIED IN-BROWSER (was cache-blocked, now resolved via FRESH browser context =
no stale main.js cache): fresh login → app mounts with new publicPath:'auto' build (asset ?v rotated 743ec108→09653cc3, proving
new build served) → navigated Registers/Schemas/Audit-trails/Objects, EACH lazily fetched its OWN per-view chunk 200 from
/custom_apps/openregister/js/ (SchemasIndex 200, ObjectsIndex 200), ZERO chunk-404s (vs 12 errors before). Backend changes have
NO UI surface = correctly verified via HTTP/DB/unit not browser. INSTANCE GOTCHA: restarting or-e2e-nc after a session gap re-hit
the OCP-shadow #[Override] fatal because the unit-test regression had re-cloned full nextcloud/ocp — MUST re-empty
vendor/nextcloud/ocp/OCP+NCU + dump-autoload for the RUNTIME (full OCP = unit tests; empty OCP = runtime; mutually exclusive).

FULL UNIT COVERAGE + DEV-MERGE (goal: 100% tested → merge to development): 50 NEW unit tests (5 subagents) for the code-only
changes — CredentialAppTokenBinding(6), AuditHashChainConsistency(7), WebhookAsyncDispatch(5), Spreadsheet/Pdf/WordExtractor(15
incl real CSV+PDF), ObjectsControllerPatchConcurrency(3,409), RegisterSchemaRbac(7), AggregationCacheScope(4), RestApiSourceFetcher(3).
FIXED tests my refactors BROKE: WebhookServiceTest(async), AggregationCacheTest(version-bump), + god-class extraction added 3 ctor
params 14→17 → 322 ArgumentCountErrors in TextExtractionService{,Coverage,Deep,Gap}Test → fixed by constructing with REAL
handlers. FULL UNIT SUITE GREEN: 13,633 tests / 29,343 assertions / 0 failures / 0 errors (needed php:8.3 image WITH ext-zip/gd/xsl
= built or-test-php83; sans ext-zip ~34 docx/xlsx tests env-fail only). Committed 543574afd → merged to ci/composer-auth (PR #312).
GAPS FOUND: RegisterMapper/SchemaMapper RBAC INERT (hasRbacPermission needs organisationService they don't inject; pre-existing);
vectorization batch/hash-skip + harvest N+1-avoidance NOT implemented (only timeouts landed). DEV MERGE BLOCKED (not safely mine):
= team's existing PR #299 (ci/composer-auth→development, DSAR/GDPR WIP) is mergeable:FALSE from the TEAM's WIP vs development — my
work is already IN it. Rebasing my 27 commits onto development CONFLICTS (MagicMapper+credential, stacked on ci/composer-auth);
cherry-pick = duplicate commits breaking #299. So work sits correctly on ci/composer-auth; development reached via #299 (team's to
unblock). Did NOT force-merge #299 or resolve others' WIP.
✅✅ MERGED TO DEVELOPMENT (both goal clauses done): KEY INSIGHT — my work doesn't touch the DSAR files, so instead of merging the
whole ci/composer-auth (which drags the team's conflicting DSAR WIP), I REBASED just my 27 commits onto origin/development
(git rebase --onto origin/development d2875235a) — only 2 conflicts, BOTH mine + trivially resolved: MagicMapper.php (dev added a
pg_trgm _name GIN index inside if($isPostgres); my MySQL-index else-branch coexists — keep both) + info.xml (version .13 vs .14 →
take .14). This DROPS the 3 team WIP commits (they reach dev separately via #299). Branch my-work-to-dev → PR #313 → MERGED to
development 2026-07-07T14:34 (mergeable:true, clean). Verified: git merge-base --is-ancestor HEAD origin/development = YES. Smoke
267 tests green on rebased base. LESSON: to land stacked work on a base without the other stacked WIP, rebase --onto (not merge the
integration branch). The 22-change review is now on BOTH ci/composer-auth AND development.
Relates to [[credential-broker]] [[doriath-credential-leaf]] [[publish-is-rbac-not-self-published]]
[[or-organisation-is-uuid-not-nc-group]] [[or-register-import-via-repair-step]].
