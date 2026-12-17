---
name: fleet-drift-sweep-2026-07-26
description: "Fleet-wide drift sweep (22 apps) — 9 new ADRs 066-074, generic-service changes, e2e coverage baseline + false-green purge"
metadata:
  node_type: memory
  type: project
  originSessionId: 700ce1db-96d9-43fd-9654-6072c78f51cd
  modified: 2026-07-28T10:44:59.698Z
  hub: hub_programmes
  visibility: public
---

2026-07-26 fleet drift sweep (backend+frontend+e2e, 10 parallel inventory
agents + synthesis). Master report: `FLEET-DRIFT-SWEEP-2026-07-26.md`
(apps-extra root); full evidence: `audit/fleet-drift-2026-07-26/` (10 files).

**New ADRs (hydra/openspec/architecture/, all Proposed):**
066 apphost-settings-plane · 067 shared-egress-plane · 068 document-gen-one-
channel · 069 bg-job/repair conventions · 070 OR-persistence-default (doriath
+launchpad off-OR BY DESIGN per Ruben 07-27 — exception ADRs still to write)
· 071 shared-frontend-runtime (cnFetch etc.)
· 072 ncvue-component-absorption · 073 vue3-ncvue-target · 074 e2e-surface-
coverage-baseline. Changes created: `openregister/openspec/changes/
apphost-settings-plane/` + `hydra/openspec/changes/consume-shared-egress-
fleet-wide/`.

**Key facts (verified):**
- Vue 3 nc-vue (^2.x): ONLY procest + hermiq. 19 apps on Vue2 beta line,
  pins beta.190→223 (zaak/openconnector/planix at .190). npm dist-tags:
  beta=1.0.0-beta.223, vue3=2.0.6.
- PreferencesController copy ×11 apps; ActionAuthService ~250 ln ×4 vs
  scholiq 40-ln AppHost stub (target); OR HandlesExceptionsTrait adopted
  5/120+ controllers; ~2,700 hand catch-blocks fleet-wide.
- 🔴 shillinq info.xml double-registered cron pairs (:51+:58, :52+:65).
- portaliq PortalObjectReader `_rbac:false,_multitenancy:false` (needs
  exception ADR); zaakafhandelapp = worst ADR-022 wrapper (15 proxy
  controllers); hermiq ConversationController 23 OR CRUD callsites.
- PDF reached 5 ways incl. scholiq PHANTOM docudesk endpoint + shillinq
  loading Dompdf from OR's vendor dir.
- 🔑 E2e false-green patterns (~20 coverage points fleet-wide): path-form
  goto on hash routers renders DASHBOARD (opencatalogi gate19+spec-coverage
  ~1550 ln, openconnector journeys/dead-letter/webhook-signing ~880 ln,
  openregister hash/path contradiction, scholiq); if-guarded asserts; dead
  routes (OR /chat+/agents in 6 spec files); nldesign 6 zero-test files;
  byte-identical visual baselines (opencatalogi). hrmq had ZERO Playwright;
  app-versions suite was on origin only (ff-merged locally 2026-07-26).
- CI gap: swc+larpingapp never run Playwright in CI; OR CI runs only
  tests/e2e/workflows (mostly fixture-gated skips); swc has no test:e2e
  script; larpingapp global-setup login selector breaks on NC34.

**Wave-2 executed 07-27 (all UNCOMMITTED in working trees):** shillinq
double-cron FIXED (kept BackgroundJob variants, ported TIME_INSENSITIVE+
no-parallel-runs; 7 unit tests green) · hrmq suite bootstrapped 70 tests
**69/70 green** (open: IntegrationAccounts redirects→/timesheets, schema
missing on instance → forced-import/orphaned-page) · opencatalogi honest
rewrite PASSED · openconnector 37/39+1 fixme — 🔴 REAL defect:
SourceDetail render crashes `TypeError: e is not a function` on
nonexistent id (test.fixme'd). 🔑 triage lessons: CnIndexPage renders NO
title heading (don't assert headings); Add-entity on custom-detail schemas
NAVIGATES to editor not modal; ground-truth API calls must fail LOUD
(401 passing a <500 guard silently branch-flips tests). Next waves:
absorption wave 1, Vue-3 migration (small apps first).

**Wave-3 executed 07-27 (UNCOMMITTED):** 🔑 **AppHost settings plane
IMPLEMENTED in OR** — GenericSettingsService + RegisterConfigResolver +
GenericSettingsControllerBase + hardened `handleApiException()` typed map;
typed `FoundationUnavailableException`/`ConfigurationMissingException`
(no silent-null); Bootstrap regs APPENDED (load-order incident); 165 tests
green, PHPCS/PHPMD/PHPStan/Psalm clean; fixed pre-existing red
BootstrapFactoryChainTest. 🔑 a `GenericPreferencesController` ALREADY
existed in AppHost → the 11 leaf copies can migrate directly. Adoption
waves 3.x deferred · doriath adr-004 + launchpad adr-002 exception ADRs
written (gate-23 suppression paths named) · openregister dead /chat+/agents
specs + AiGroup menu-layout entries purged · swc test:e2e added · larpingapp
NC34 login FIXED (suite could never run before) then needed
`expandNavGroups()` — links sit in collapsible groups.
🔑🔥 **hermiq 27 failures = deployed bundle built from PUBLISHED nc-vue dist,
not LOCAL_LIB** — verified in the deployed sourcemap + grep of
js/hermiq-shared-nc-vue.js (`node_modules/@conduction/nextcloud-vue/dist`).
That's the known [[ncvue-published-dist-vue-runtime-bug]] failure:
CnAppRoot renders NOTHING, silently, zero console errors → explains 0
occurrences of `data-testid-page-id`/`cn-nav-entry` in the deploy. ACTION:
next hermiq deploy MUST build with LOCAL_LIB. Did NOT rebuild (parallel
session holds feat/agent-graph-builder there). Lesson: before triaging e2e
reds, grep the DEPLOYED bundle for the selector AND check what the nc-vue
chunk was built from — both read exactly like an app defect.
🔴 **07-27 the dev instance BRICKED mid-session** (`needsDbUpgrade:true`,
APIs 503, no occ upgrade running) → invalidated openregister/larpingapp/
hermiq live runs (25x page.goto timeouts, ZERO assertion failures = the
tell). Did NOT run occ upgrade (parallel sessions; concurrent upgrades
never converge) — escalated to Ruben. larpingapp's global-setup now has a
health poll that FAILS LOUD on needsDbUpgrade instead of producing
misleading timeouts — port this to every app.
🔑🔥 **larpingapp e2e FINISHED 07-28: index-pages 24/24 GREEN** (was 24
failing). SIX stacked pre-existing bugs in a suite that could NEVER run
(NC34 login change hung globalSetup, so nothing executed for months):
(1) `networkidle` ×16; (2) `.app-navigation a[href=…]` matches NOTHING —
entries are NcAppNavigationItem `<li>`s, use `[data-testid="cn-nav-entry-<manifest
menu id>"]` under `[data-testid="cn-nav"]`; (3) 🔑 a blanket
`[aria-expanded="false"]` sweep is WRONG — **EVERY** entry carries it
(18/18), so the sweep clicks Dashboard and navigates away; (4) plain
`.click()` HANGS on NC nav (hover-revealed → actionability never settles) →
`force:true`; (5) 🔑 the `.icon-collapse` "Open menu" button is a **NO-OP**
for disclosure — the `<a href="#" aria-expanded>` IS the control (measured
both); (6) view-mode toggle is Cards/Table **buttons** in a `group "View
mode"`, NOT `input[type=radio]`. Helper extracted to `tests/e2e/_nav.ts`
(3 byte-identical broken copies existed — that duplication is why fixing
one changed nothing and it read as environmental).
🔑 **DATA-layer debt (same file):** `resolveSchemaIds()` existed to resolve
schema ids from the app's settings API but crud-persistence NEVER CALLED IT
→ hardcoded `item:22` bound to **scholiq's QTI schema**; larpingapp's real
one is `larping_item` (1469). Schema 21 `skill` is shared by **12
registers** and now requires `title` (larpingapp's own register.json says
`name`) — cross-app slug collision (OR#2150 class) breaking the APP, not
just tests. `character.ocName` is a `$ref:19 format:uuid` RELATION to a
player, not a display name.
🔥🔥🔑 **07-28 CloudEvent RECURSION — the guard existed and was INERT.**
openconnector's `CloudEventListener::isSelfReference()` compared
`$object->getRegister()`/`getSchema()` (which return **numeric IDs as
strings**, e.g. "65"/"25") against the SLUGS 'openconnector'/'event' → always
false → the documented, registered recursion guard never fired once.
Result: creating a CloudEvent is itself an OR object create, which re-entered
the listener forever. Measured: **255 CloudEvents per ONE object create**;
table at 45,715 rows of which 45,398 (99.3%) had
`source=/objects/com.nextcloud.openregister.object.created` (events born of
events), 3–5k/hr, creates >150s and never returning.
FIX = resolve slugs→ids ONCE and compare id-to-id (`EventService::
getSelfSchemaIds()` + static cache in the listener; fails OPEN + warns).
**Verified: 255→1 event/create, HTTP 000→201 Created, 383→70 log lines.**
Still 62.8s (fan-out + per-item schema re-resolution remain — see the change's
tasks 3/4: move to QueuedJob, cache subscriptions).
🔴🔑 **DEPLOY-PATH TRAP that invalidated 2 earlier "fixes":** compose maps
`../openregister/custom_apps/openconnector` (a **gitignored deployment
artifact**, owned by www-data) — NOT the `apps-extra/openconnector` repo.
That artifact is **1,536 lines AHEAD** of the standalone repo (Forms adapters,
ExecutionTraceContext, SensitiveFieldRegistry). So edits to the repo NEVER
run, and reading the repo gives WRONG answers about live behaviour (it told
me CloudEventListener wasn't registered; live, it is). docudesk maps
`../docudesk` directly, so ITS fixes did land — hence the confusing partial
results. 🔑 **Canary-test a mount before trusting any edit:
`echo x > app/CANARY.txt && docker exec nextcloud cat …/app/CANARY.txt`.**
Source-of-truth for openconnector is UNRESOLVED — the fix currently lives only
in the artifact.
✅🔑 **07-28 SCHEMA-COLLISION BACKWARDS DEDUP SHIPPED** —
`openregister/lib/Command/DedupCollidedSchemasCommand.php` +
`occ openregister:schemas:dedup [--apply] [--register=] [--schema=]`
(dry-run by DEFAULT, transactional). Closes the #2150 gap: that fix is
PREVENTIVE-only ("no data dedup" by design), so pre-existing shared rows
persisted. 🔑 Ownership rule = register whose `application` == the schema's
`application`, else lowest register id. 🔑🔥 **No row migration needed —
storage is ALREADY per register+schema (`oc_openregister_table_<reg>_<schema>`,
2728 tables), so the split is: clone schema → repoint register.schemas →
RENAME the table → **UPDATE the rows' `_schema` column** (that last step is
easy to miss: the rename leaves 139 rows still saying `_schema=21`, so any
schema-filtered query/RBAC scoping misses them).
VERIFIED on larpingapp: schema 21 `skill` (app=pipelinq, required=["title"])
was shared with larpingapp+pipelinq-default → larpingapp now owns **5440**
(140 rows intact), pipelinq keeps 21, pipelinq-default gets 5441. Then a
FORCED register re-import flipped 5440's `required` ["title"]→["name"], and
a create with `name` ONLY succeeded (previously HTTP 400 "required property
(title) is missing"). 🔑 dedup alone is HALF the fix — the clone inherits the
squatting app's shape; the forced re-import is what restores your own.
Fleet scope: **761 schemas shared** (646×2, 95×3, 18×4, 1×5, 1×6) — dry-run
sweep before applying.
⚠️ my own bugs while building it: `--` inside an XML comment broke info.xml
and took down ALL of occ; and a missing transaction let the clone INSERT
commit while the repoint UPDATE failed (Postgres "could not determine
polymorphic type" — CAST every param inside `to_jsonb()`), orphaning 2 rows.
🔴🔥 **07-28 OR object CREATE takes MINUTES — 5 stacked causes, 4 fixed.**
⚠️ CORRECTION: my "POST 100s→1.67s FIXED" claim was WRONG — that 1.67s was
an HTTP **503** from a bricked instance, i.e. a fast error, not a fast
write. Verify the STATUS CODE before declaring a perf win.
Final evidence chain (each excluded in turn): not DB-locked (pg_stat clean),
not CPU (apache 5%), not outbound HTTP (only :5432 + curl), not the stale
lock (cleared), not fan-out (21 subs). Multi-sampling pg_stat_activity
DURING the request finally showed it: **sequential INSERT/SELECT into
`oc_openregister_table_65_25` + a `SELECT … oc_openregister_schemas` per
item** — i.e. a POST to register 8/schema 19 (larpingapp player) fans out
into openconnector `event_message` writes that RE-RESOLVE THE SCHEMA PER
MESSAGE. 🔑 single-sampling showed "<no active query>" and misled me for
several rounds — SAMPLE REPEATEDLY.
Amplifiers found+fixed along the way: (1) docudesk array-cast flood; (2)
openconnector `eventId` legacy-field; (3) `debug=true` in config.php forcing
every `->debug()` to disk REGARDLESS of `loglevel` (40k→5.8k lines/request —
🔑 loglevel alone does nothing while debug=true); (4) STALE EXCLUSIVE lock
`oc_file_locks key=openregister/audit-seal lock=-1` → `AuditHashService`
burns 3×50ms per audit row fail-soft (707 rows ≈ 106s); cleared by
`occ maintenance:repair`. 🔑 a stale lock survives container restart + DB
upgrade + maintenance cycling (TTL in the future); aborting in-flight
requests (curl --max-time) can orphan it.
🔴 **hermiq left a git MERGE CONFLICT in `lib/AppInfo/Application.php`
(`UU`, `<<<<<<<` at ~line 152)** → PHP ParseError → `occ upgrade` fatals on
hermiq → WHOLE INSTANCE stuck `needsDbUpgrade` forever (never self-heals).
Unblocked by `occ app:disable hermiq` (reversible, no file touched) then
upgrade + `maintenance:mode --off`. **RE-ENABLE hermiq after the merge is
resolved.** 🔑 one app mid-merge bricks the shared instance and the symptom
points nowhere near the cause.
(superseded detail below)
🔴🔥 **07-28 OR WRITE PATH HUNG FLEET-WIDE — root-caused + FIXED (2 cross-app
defects on the object-write path).** Symptom: every
`POST /apps/openregister/api/objects/<reg>/<schema>` hung 100s+ (HTTP 000)
while GET returned ~1s. **ONE create emitted 6,623 log lines.** Causes:
(1) **docudesk `GrondslagProposalService`** `(string)` cast on ARRAY-valued
OR props (lines ~322/330) → 6,240 "Array to string conversion" per create
→ fixed with a scalar-guarded `asString()`;
(2) **openconnector `EventService::createEventMessage()`** wrote
`$event->getUuid()` into `eventId`, which the schema declares `integer`
(LEGACY FK, cleanup #821) — the UUID field is `event`, never set → every
event message failed validation **~697× per create** → now writes `event`.
Result: POST 100s→**1.67s**, log 6,362→**24 lines**. 🔑 Neither is visible
to unit tests — only a LIVE write shows it, and no e2e suite could exercise
writes while the suites were inert. Same family as the poison-bg-job
incident: one app's hook on a shared foundation path degrades the fleet.
🔑 opcache `revalidate_freq=60` on the dev instance — after editing a PHP
file, WAIT >60s before re-testing or you measure the stale copy.
🔑 Schema-collision fix (OR#2150 per-register slug uniqueness) IS live in
the deployed tree, but it is **preventive only** — the design says
explicitly "no data dedup, cannot fail on existing rows". Pre-fix collided
rows persist (schema 21 `skill` shared by 12 registers, now requiring
`title` vs larpingapp's `name`), and runtime slug-scoping cannot help an app
whose config stores a NUMERIC id (larpingapp `skill_schema=21`).
Remedy = FORCED register re-import so the app mints its own schema (cf.
`larping_item` 1469, already owned). Fleet risk: any app configured against
a pre-fix shared schema id.
🔑🔥 **`waitForLoadState('networkidle')` NEVER settles on Nextcloud** — the
notification poll keeps the network permanently busy, so each call silently
burns its FULL budget (a `.catch(()=>{})` hides the throw but not the cost).
larpingapp's `freshNav()` had TWO → every index-pages test timed out even at
90s, on a quiet host. Use `waitUntil:'domcontentloaded'` + explicit element
assertions as the readiness signal. openconnector already documents this;
larpingapp/others never got the memo — **grep the fleet for networkidle**.
🔑🔥 **PROVEN 07-27: the kernel OOM-killer kills Chrome mid-test** —
`kern.log`: `oom-kill:...task=chrome` / `Out of memory: Killed process
(chrome)` with swap at 5Mi free. Playwright surfaces this as
`Target page, context or browser has been closed` → which then reads as a
bare `Test timeout of Nms exceeded`. So a memory-starved host is
INDISTINGUISHABLE from an app defect in the report. **Check
`grep -i oom /var/log/kern.log` + `free -h` BEFORE triaging any e2e red.**
Diagnostic ladder that worked: histogram the failure types (all-timeouts +
ZERO assertion failures = environment) → instrument the helper with
per-step timing → the step where the browser "closes" is the OOM.
🔑 Host post-mortem 07-27: e2e reds were memory, not CPU — `Committed_AS`
46GB vs `CommitLimit` 28GB (165% overcommit), 244Mi free RAM + 15/16Gi swap,
one parallel `webpack` holding 5.7GB, 27-31 containers (13 = idle La Suite
`docs-*`). Signature of an env-caused run: mass `page.goto` timeouts with
ZERO assertion failures. Fix = hardened global-setup (health POLL rejecting
needsDbUpgrade/maintenance + cold-start goto retry), now in larpingapp AND
openregister. ⚠️ `hermiq-cilocal-nc` is ACTIVE (6.7k log lines/30m) — don't
reap "stale" CI containers without checking logs first.
🔑 openregister router question SETTLED EMPIRICALLY: **HASH wins** —
path-form `/apps/openregister/registers` becomes `.../registers#/` (no
heading, no Add button); the "manifest-v2 shell uses PATH routing" comments
in the CRUD specs were FALSE and are removed.

Related: [[cross-app-leaf-render-vue-major-bound]],
[[share-the-contract-not-just-the-component]],
[[or-dead-ci-gates-hid-17-real-bugs-2026-07-26]].
