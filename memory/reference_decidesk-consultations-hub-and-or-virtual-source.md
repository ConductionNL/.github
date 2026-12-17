---
name: decidesk-consultations-hub-and-or-virtual-source
description: decidesk consultations-engagement-hub SHIPPED+ARCHIVED; OR has NO virtual-schema-over-leaf yet (blocks action-items REQ-AI-DECK-006)
metadata:
  node_type: memory
  type: project
  originSessionId: ae0cf3a4-034c-44bf-a690-aa6f82212036
  hub: or-gotchas
  visibility: public
---

# decidesk consultations hub (DONE 2026-06-23) + OR virtual-source finding

## consultations-engagement-hub — APPLIED, LIVE-VERIFIED, ARCHIVED, PUSHED (decidesk dev)
Commits: impl 50b0fb1e, archive 6fa49650 (origin/development). Archived at
`openspec/changes/archive/2026-06-23-consultations-engagement-hub/`; 7 reqs synced into
`openspec/specs/p3-citizen-participation/spec.md`.

**Decisions (product owner 2026-06-23):** hub name=**Consultations**; tenders in decidesk scope
ONLY for publish→manage-responses→award (authoring=procest, bidding=pipelinq CRM); participatory-budget
becomes a `consultationType`; keep the hub-wide Moderation queue alongside the per-consultation tab.

**What shipped:** PublicConsultation (slug `public-consultation`, v0.3.0) is now a supertype with stored
`consultationType` (citizen-participation|market-consultation|tender|idea-box|participatory-budget) +
additive optional per-type fields + a shared `x-openregister-lifecycle` transition map (status enum
broadened to the union). ConsultationReaction got voteCount + proposalTitle/proposalAmount. IA: ONE
Consultations menu leaf + retained Moderation queue (Participation + Participatory-budgets top-level
leaves removed; Participation + BudgetRounds pages retained off-menu). Manifest fragment
`src/manifest.d/citizen-participation.json`: `quickFilters` All·Citizen·Market·Tenders·Idea box·
Participatory budgets (server-side `consultationType` filter, Decisions/Motions pattern; budgets chip
ALSO deep-links page/route→BudgetRounds). New `src/components/tabs/ConsultationReactionsTab.vue` (props
objectId?/register/schema) — per-consultation Reactions tab on ConsultationDetail + reused hub-wide by
the refactored `ModerationQueuePage.vue` (no objectId). registry.js registers it via `page()`.

**KEY GOTCHA — reaction→consultation link:** reactions store their consultation via OR's generic
`relations: [{register,schema,id}]` array (set by ReactionIntakeService), NOT a writable `consultation`
property → direct object POST of a `consultation` field is STRIPPED. Filter scoped reactions with
`_relations.public-consultation=<id>` (proven in ParticipationPublicationService.buildReactionDigest).
quickFilter chip icons rendered as "?" for unknown icon-* classes → dropped icons.

**Live test on :8080:** re-import v0.3.0 schema via `POST /apps/decidesk/api/settings/load` (admin-only,
the AppHost `settings#load` route; decidesk uses `Routes::standard()`). Seed via OR object API
`POST /apps/openregister/api/objects/decidesk/{public-consultation|consultation-reaction}` — consultationType
persisted (5 types created), reactions need the `relations` array. Verified: 6 chips, Type column,
Tenders→1 row, Reactions tab shows scoped reactions, approve removes it, 0 console errors.

**DEFERRED follow-ups (marked [~] in tasks, softened in spec, NOT done):** (1) migrate legacy
ParticipatoryBudget/BudgetProposal data into participatory-budget consultations (BudgetRounds page
retained transitional, no hard delete); (2) render tender link-out to procest (`procestProcessRef`
field exists) + surface pipelinq responses read-only.

## action-items-vtodo-deck-reconcile (decidesk) — spec resolved, NOT applied; BLOCKED on OR
ActionItem = read-only projection of authoritative VTODOs (REQ-AI-DECK-004); REQ-AI-DECK-006: the
virtual-schema-over-leaf mechanism is an **OpenRegister capability**, not a decidesk copier.

**OR investigation verdict (2026-06-23): OR does NOT today expose a CalDAV/leaf source as queryable
virtual OR objects.** Object read path is HARDCODED to MagicMapper (ObjectService::find →
GetObject::find → MagicMapper::find) — no pluggable object-source layer. Foundations exist but are
adjacent: IntegrationProvider has a `query-time` storage strategy (live read, no copy) but only for
SUB-RESOURCE integration endpoints, not schema-level objects; SystemEntityObjectAdapter shows the
virtual-ObjectEntity-wrapper pattern; RegisterCalendar.php is a read-only projection of OR objects→
ICalendar; `Db/Source.php` is COPY/harvest-into-OR (sync), not live projection; TaskService/CalDAV
links VTODO→OR (outbound), not OR→VTODO projection. No `x-openregister-object-source` schema key.

**To unblock action-items, an OR change must land FIRST** (~3-5 files, no DB change): new
`ObjectSourceProvider` interface (parallel to IntegrationProvider) + `ObjectSourceRegistry` +
`x-openregister-object-source` schema key + `GetObject::find()` delegating to the provider when present
(else MagicMapper fallback) + a CalDAV-VTODO provider returning non-persisted ObjectEntity instances.
Read-only (mutations via the VTODO write path). Then decidesk's ActionItem schema declares the source
and binds declaratively.

## OR object-source-providers — IMPLEMENTED + PR OPEN (2026-06-23)
OpenSpec `object-source-providers` authored (proposal/design/spec/tasks, strict-valid) AND implemented
on branch `feature/object-source-providers` → **Codeberg PR #200** (base `development`).
- `lib/Service/ObjectSource/`: ObjectSourceProvider (interface, read-only find/findAll/count, no CRUD),
  ObjectSourceRegistry (first-wins, mirrors IntegrationRegistry), CalDavVtodoObjectSourceProvider
  (reuses TaskService::getAllUserTasks → results[]; maps summary/description/status/due/priority/
  completed→fields, uid→uuid; isEnabled = tasks|calendar installed).
- Schema: `x-openregister-object-source` added to ANNOTATION_VOCABULARY (folds into configuration);
  `Schema::getObjectSource(): ?array` (validates provider non-empty string).
- `GetObject::find/findSilent/findAll` delegate via `resolveObjectSource()` guard BEFORE MagicMapper;
  missing/disabled provider → empty + warning (never DB fallback); null → DoesNotExistException (404).
- `SaveObject::saveObject` + `DeleteObject::deleteObject` throw read-only-projection RuntimeException.
- DI: `registerObjectSourceProviders()` (shared registry + provider services) + `bootObjectSourceProviders()`.
- GOTCHAS: ObjectEntity `created` is `?DateTime` (don't set a string); getAllUserTasks returns
  `{results,total}` not a list; PHPStan flags dead `?? ''` on typed `provider:string` (capture source
  in a var); Application.php has pre-existing IAppContainer baseline drift (lines 643/864/886, NOT mine).
- Verified: PHPCS 0 / Psalm 0 / PHPMD clean / PHPStan clean on new code; 7 unit tests / 21 assertions
  green; occ boots OR cleanly.
- **LIVE-VERIFIED end-to-end on :8080 (PR head 34f00e20c):** a probe register+schema with
  `x-openregister-object-source: caldav-vtodo`, listed via GET /api/objects/{reg}/{schema}, returned
  the acting user's CalDAV VTODO as a virtual object (total=1, title/status mapped, no DB row); POST→403
  read-only. Live testing caught TWO gaps unit tests missed:
  (1) the HTTP LIST endpoint does NOT use GetObject::findAll — it uses `ObjectService::searchObjectsPaginated`
  AND `ObjectsController::index` has a magic-mapped fast path hitting MagicMapper directly. Fixed:
  `paginateObjectSource()` guard in searchObjectsPaginated + gated the controller magic-mapped branch
  with `&& $schemaEntity->getObjectSource()===null`. (2) `isEnabled()` checked tasks/calendar APPS, but
  VTODOs live in core `dav` (tasks/calendar are optional UIs) → checked `dav`.
- **OPCACHE GOTCHA (:8080):** opcache.validate_timestamps=On, revalidate_freq=60 → `apache2ctl graceful`
  does NOT reliably reload changed PHP within 60s. Use `apache2ctl -k restart` (full) to force fresh
  opcache when bind-mounted PHP edits must take effect immediately.
- **Next:** merge PR #200 (CI runs 667-669 were queued/None — Codeberg stuck pattern), then implement
  decidesk `action-items-vtodo-deck-reconcile` (bind ActionItem schema to `caldav-vtodo`; move the
  extraction WRITE path to VTODOs FIRST — else the read-only-projection write-guard 403s extraction;
  Deck-leaf board).

## decidesk branch triage + cleanup (2026-06-23)
Triaged decidesk's stale branches. Found 5 GENUINELY-UNDONE governance feature proposals (never
entered opsx, absent from dev) → RESURRECTED into active openspec queue on development (commit
b463956c): commissievergaderingen, motie-amendement-administratie, fractievoorzitter-fractie-koppeling,
notubiz-ibabs-griffie-koppeling, raadsvergadering-livestream-transcript (4/5 use legacy specs.md →
need specs/<cap>/spec.md modernization when picked up). Merged decidesk PR #85 (CI app-tests inline
fix) + OR PR #200 (object-source-providers) to development. The two untracked openspec dirs
(decidesk-contract-decision-hub/retire-motions-nav) were stale duplicates of already-archived work → removed.

Branch cleanup: decidesk remote had **239 branches** (mostly presync-*/build/*/feature/* pre-2026-06-13-
consolidation artifacts). Deleted ~169. **GOTCHAS:** (1) local `git branch -r` was stale AND incomplete
— ALWAYS use `git ls-remote --heads origin` as authoritative. (2) `git push --delete` is ATOMIC — one
missing ref aborts the batch; use `--no-atomic` + colon-refspec `:refs/heads/<name>`. (3) **Aggressive
bulk ref-deletion on Codeberg/gitea triggers a STUCK server-side `packed-refs.lock`** ("Unable to create
packed-refs.lock: File exists") that blocks ALL ref-writes (incl. pushes to development) until it clears
server-side — back off, delete in small (~10) spaced batches, don't hammer. 60 disposable presync-* snapshots
remain blocked by this lock (retry once cleared). FULL recovery backup of all 239 branch→SHA at
scratchpad/decidesk-branch-backup-FULL-2026-06-23.txt. Kept: development/main/beta/documentation/consolidated/
gh-pages + secure/wip-2026-06-08(+c) + pre-codeberg snapshots.

## OR object-source SCOPING shipped (2026-06-23, PR #202 merged)
CalDavVtodoObjectSourceProvider now scopes to the BOUND register+schema (filters VTODOs by numeric
X-OPENREGISTER-REGISTER/-SCHEMA == bound ids) instead of returning ALL the user's tasks. Config escape
hatches: unscoped:true | register/schema (int override) | schemas (int[]). matchesScope() helper.
8 unit tests/25 assertions green; merged to OR development (0ae8862cf). So decidesk binding needs NO
special config — default scoping works IF action-item VTODOs are linked to the action-item schema.
NOTE: OR working tree has unrelated concurrent Quality/MDM WIP (lib/Service/Quality/, data-quality-scoring,
mdm-foundation) — NOT mine, left alone.

## decidesk action-items conversion — PLAN (next, atomic change required)
decidesk push-lock cleared (presync deletes from the branch-cleanup may still be pending but pushes work).
Write sites to convert from saveObject(ActionItem) → VTODO: ActionItemExtractionService:167,
DecideskToolProvider:926, OverdueActionItemsJob:126 (update→overdue). VTODO write = OR
TaskService::createTask(registerId,schemaId,objectUuid,title,data) — link to (decidesk, action-item, uuid).
**MUST be atomic:** binding action-item schema read-only (x-openregister-object-source:{provider:caldav-vtodo,
readOnly:true}) makes ALL saveObject(ActionItem) 403 → convert every writer in the SAME commit or extraction
breaks. Dashboard fetchCollection('action-item') then auto-returns the projection (no FE change).
MigrateActionItemsToDeckLeaf.php already exists (archived migrate-action-items-to-deck-leaf 2026-06-10) —
verify/run for existing-data migration. TWO design decisions pending user: (1) OverdueActionItemsJob —
derive 'overdue' from dueDate<now at read time (retire the write) vs keep updating VTODO status; (2)
action-item VTODO identity/link model. Deck-leaf board from prior issue-5 work.

## OR object-source FOUNDATION COMPLETE (2026-06-23): 3 PRs merged to OR development
#200 object-source-providers + #202 scoping (bound register+schema) + #203 field round-trip
(non-core fields e.g. assignee via base64-JSON X-OPENREGISTER-DATA in createTask, decoded in
vtodoToArray/extractOpenRegisterProperties, merged in provider toObjectEntity). Local OR dev at d2fea3463.
A VTODO-backed read-only projection is now FAITHFUL to any bound schema. decidesk conversion fully unblocked.

## decidesk action-items conversion — ATOMIC change, NOT yet started (all blockers cleared)
Decisions: overdue=derive-at-read (retire OverdueActionItemsJob write; widgetLogic.js already derives
client-side from dueDate); VTODO identity = link (decidesk, action-item, uuid) + source relation (default
scoping works). Writers to convert from saveObject(ActionItem)→TaskService.createTask, ALL in one commit
(binding makes saveObject 403): ActionItemExtractionService:167, DecideskToolProvider:926,
**MigrateActionItemsToDeckLeaf:360/428/540 (ALSO uses saveObject despite "VTODO" docblock — spec/impl drift)**,
OverdueActionItemsJob:126 (retire write). Plan: add a decidesk ActionItemWriter helper (resolve numeric
decidesk registerId + action-item schemaId via OR Register/SchemaMapper; getAllUserTasks... no — createTask;
build data{summary,status,due,description,fields:{assignee,taskStatus,...}}); route all writers through it;
add x-openregister-object-source:{provider:caldav-vtodo,readOnly:true} to action-item schema; re-import schema
(POST /apps/decidesk/api/settings/load); dashboard fetchCollection('action-item') auto-returns projection
(no FE change). LIVE-TEST: extraction→VTODO appears as projected action-item + Tasks app + deck card; KPI;
migration idempotent. createTask data fields: summary/status/priority/description/due + (now) fields map.

## decidesk action-items: KEYSTONE built (2026-06-23, branch feature/action-items-vtodo)
ActionItemWriter (lib/Service/ActionItemWriter.php) — create/update/delete action items as CalDAV VTODOs
via OR TaskService (createTask/updateTask/deleteTask + locate-by-uid via getAllUserTasks). Resolves numeric
decidesk register + action-item schema ids via OR RegisterMapper/SchemaMapper find(slug). toTaskData maps
core VTODO fields + rides ALL non-core fields (assignee, taskStatus, source relations) in data['fields']
(→ X-OPENREGISTER-DATA round-trip). mapStatus open→NEEDS-ACTION etc. PHPCS 0 / PHPStan clean. NOT wired yet
(committed on feature branch, breaks nothing).
FULL BLAST RADIUS (the atomic switch, all in ONE commit or extraction/UI break):
- PHP writers→ActionItemWriter: ActionItemExtractionService:167 (create), DecideskToolProvider:926 (create),
  OverdueActionItemsJob:126 (RETIRE write — derive overdue at read; widgetLogic already derives client-side),
  MigrateActionItemsToDeckLeaf:360/428/540 + :548 delete (migration; **HARD EDGE: repair step has no user
  session → CalDAV createTask needs per-user impersonation; legacy app-local action-items VANISH from UI once
  schema is read-only unless migrated to VTODO**).
- FRONTEND CRUD (calls store.saveObject/deleteObject('action-item') → OR object API → 403 after binding) →
  must call NEW decidesk VTODO-write endpoints: ActionItemCaptureModal.vue:115 (create),
  DecisionActionItemsTab.vue:176 (create/update) + :187 (delete). Needs ActionItemController + routes
  (route-auth + no-admin-idor gates) wrapping ActionItemWriter; then frontend rewire + npm build.
- BIND: add x-openregister-object-source:{provider:caldav-vtodo,readOnly:true} to action-item schema;
  re-import (POST /apps/decidesk/api/settings/load). Readers (fetchCollection) need no change.
- LIVE-TEST: extraction→VTODO projection + Tasks app + deck card; UI create/edit/delete; KPI; migration idempotent.

## action-items-vtodo-deck-reconcile — DONE, MERGED, LIVE-VERIFIED (2026-06-23)
Atomic switch SHIPPED to decidesk development (PR #91, 3cb3367c) + OR development (PRs #200/#202/#203/#205).
Action items are now a READ-ONLY VTODO projection:
- action-item schema bound to x-openregister-object-source:{provider:caldav-vtodo,readOnly:true} (v0.2.0);
  object API rejects writes (403), reads serve VTODOs scoped to the schema (faithful: assignee/taskStatus
  round-trip via X-OPENREGISTER-DATA). info.xml 0.3.0→0.3.1.
- New lib/Service/ActionItemWriter.php (create/update/delete via OR TaskService; resolve ids via
  RegisterMapper/SchemaMapper find(slug); flatten existing fields on update so unchanged ones survive).
- New lib/Controller/ActionItemController.php + routes POST/PUT/DELETE /api/action-items (NoAdminRequired,
  user-scoped CalDAV = inherent IDOR safety). Frontend src/services/actionItemApi.js; rewired
  ActionItemCaptureModal + DecisionActionItemsTab (create/update/delete → endpoints; reads unchanged).
- ActionItemExtractionService + DecideskToolProvider → ActionItemWriter. OverdueActionItemsJob retired
  to no-op (overdue derived at read from dueDate; widgetLogic.js already does this). MigrateActionItemsToDeckLeaf
  retired to no-op.
- OR gained (this session): updateTask also writes X-OPENREGISTER-DATA (faithful field round-trip on update).
LIVE-VERIFIED :8080: create→VTODO→projection (assignee='Wethouder…' faithful, scoped count=1); object-API
write→403; update title+taskStatus preserves untouched assignee; delete→count 0; new bundle 0 console errors.
GOTCHAS: projected object id == VTODO uid (@self.id); Codeberg flaky during this push (408/500/504 — retried,
all merged); the `metadataSource` console error on decision detail is a pre-existing CnObjectMetadataWidget
(nc-vue) issue, NOT this change.
REMAINING (housekeeping, not blocking): mark action-items-vtodo-deck-reconcile tasks.md done + opsx-archive;
legacy task/delegation→VTODO data migration (per-user CalDAV) is a documented follow-up; UI form-submit not
driven end-to-end via harness (Vue NcTextField v-model) — backend endpoints the frontend calls are proven.

## Housekeeping (2026-06-23): archived change + fixed 2 pre-existing DI bugs (decidesk dev c8ded32a)
- Archived action-items-vtodo-deck-reconcile (tasks marked done/deferred; REQ-AI-DECK-004/005/006 synced
  into action-item-board-via-deck-leaf main spec; moved to openspec/changes/archive/2026-06-23-...).
- composer check:strict sweep: phpcs lib-wide = 0 ERRORS (31 non-gating warnings). decidesk phpstan locally
  ~86 errors but DOMINATED by cross-app false positives (OCA\OpenRegister\AppHost\* unknown when decidesk
  analyzed standalone — CI resolves; "defer phpstan to CI"). Found + fixed 2 GENUINE runtime-breaking DI bugs
  (orchestration drift, pre-existing, NOT mine): (1) PublicationEligibilityService registered TWICE — 2nd
  registration `new PublicationEligibilityService()` 0-args vs required container+logger; NC DI last-wins →
  shadowed correct reg → would fatal on resolve. Removed duplicate. (2) MinutesController DI factory omitted
  required ctor arg $minutesDocumentService → would fatal on resolve. Added it. VERIFIED both resolve OK via
  occ DI. The 1 remaining Application.php phpstan note (registerEventListener listener string) is a cross-app
  AppHost false positive (resolves at runtime).
- FLAGGED (not fixed): nc-vue CnObjectMetadataWidget.metadataSource TypeError (reads @self on undefined
  objectData) — real pre-existing bug; fix = null-guard `(this.objectData && this.objectData['@self'])||{}`;
  NOT touched because nextcloud-vue is mid-WIP on feat/dashboard-embeddable (33 uncommitted files) — apply on
  a clean nc-vue branch.

## Remaining-work pass (2026-06-23)
- nc-vue CnObjectMetadataWidget.metadataSource undefined-objectData guard → FIXED + MERGED (PR #35 → beta;
  +CnObjectMetadataWidget.spec.js 3 tests, jest green). Done via a git WORKTREE off origin/beta
  (/tmp/ncvue-meta + symlinked node_modules) so the feat/dashboard-embeddable WIP (33 uncommitted files) was
  untouched; worktree removed after. Reaches decidesk live only after nc-vue publishes a new beta + decidesk bumps.
- STILL OPEN (genuine features, not quick cleanups, scoped follow-ups): (1) Deck-card parity — registerBuiltinIntegrations()
  registers the Deck integration but DecisionActionItemsTab is a CnDataTable (works via VTODO endpoints);
  rendering action-item VTODOs as Deck cards needs the Deck app installed (env has only core dav) + a VTODO→Deck-card
  leaf. (2) Legacy task/delegation→VTODO data migration — needs a per-user background job (CalDAV needs user context;
  repair step can't); 0 legacy data in dev env.
