---
name: spectr-data-ingestion-and-cron-gap
description: "Spectr NC app (:8080 register 2444) data-parity state, ETL portability bug, and the OpenBuild virtual-app cron/scheduling gap"
metadata:
  node_type: memory
  type: project
  originSessionId: bfd70571-4335-47cf-a887-5165737ba5e0
  hub: hub_programmes
  visibility: public
---

## Spectr on :8080 (register `spectr` = id 2444) — parity investigation 2026-07-09

The 2026-07-07 "Spectr Full Bootstrap" (config 159, `spectr/bootstrap/spectr_full.json`) created 2 registers + **37 schemas** + 7 OpenConnector Sources + 7 Synchronizations + 6 Jobs + only **~8 demo seed objects** (5 laws, 3 competitors). It's a scaffold; **ingestion had never run on this instance**. The 2026-07-05 "690 marketplace + 82k tenders" was on the SEPARATE spike instance `:8180` (spectr-spike compose), never on `conduction-postgres` — so nothing was lost here, just never loaded.

**Source of truth** = `intelligence-db` (Specter Postgres, `docker exec intelligence-db psql -U specter -d intelligence`, :5433): tenders 81,950 · requirements 157,991 · marketplace_apps 2,950 · laws 46 · law_articles 7,824 · competitor_apps 1,474. It is NOT a runtime feed for the NC app — the app's OpenConnector Sources (#323-329) pull the same EXTERNAL public APIs (TenderNed/TED/BOAMP/App Store/BWB) directly. intelligence-db is (a) parity reference, (b) one-time ETL seed origin.

**Register 2445 `openbuild-spectr-production` is EMPTY but LOAD-BEARING** — a config anchor so `applicationVersion.register` (pattern `^openbuild-…$`) resolves. Do NOT prune. Manifest reads only from register `spectr` (2444).

## Why nothing self-runs (operational cron gap)
- NC `backgroundjobs_mode` unset = **ajax** (no cron.php driver, no cron sidecar container — `nextcloud` runs apache only). So OpenConnector's `JobTask` TimedJob (`last_run=0`) never executes → spectr Jobs #55-60 (`SynchronizationAction`, enabled, `next_run=NULL`) never dispatch. Fix = add a cron sidecar / scheduled `cron.php` + `occ background:cron`. But do NOT blanket-cron on :8080: job #60 = TenderNed 82k = the scale firehose that belongs on an isolated instance.
- **BWB laws connector (source #324, sync #181) is broken** — `test` fetched 0 objects in 49s (dot-path limitation). Laws must use the CSV/ETL path, not the connector.

## Data loads: use OR CSV bulk-import, NOT per-row connector
Path = `POST /apps/openregister/api/registers/2444/import` with `-F file=@chunk.csv -F schema=<slug> -F validation=false -F events=false` (basic auth admin:admin). ~1,500 obj/sec server-side (vs connector ~0.3/sec). Pre-exported chunks live in `spectr/etl/*.csv` (`etl_export.py` from intelligence-db, deterministic uuid5 ids → idempotent; `requirement.tenderRef` = uuid5 of source tender_id, matches parent). `bulk_load.sh` loops ALL chunks (tenders+reqs+laws) — for a bounded load run only the law/lawArticle/marketplace chunks by hand.

**DONE 2026-07-09:** laws (46) + lawArticles (7,824) imported to register 2444 at full parity, 0 errors, magic tables `oc_openregister_table_2444_4389`/`_4390` created.

### ETL portability BUG (found + fixed on :8080)
`etl_export.py` `BWB_SEEDED_LAW_UUIDS = {7,17,18,19,34 → hard-coded SPIKE uuids}` skips re-emitting the 5 BWB-connector-seeded laws and points their articles' `law_ref` at the spike's uuids. On any OTHER instance the BWB connector seeds those 5 laws with fresh RANDOM v4 uuids, so those articles orphan (1,206 articles incl. Omgevingswet 949, GDPR, Archiefwet, Digital Gov, Re-use). Fixed on :8080 by re-pointing `law_ref` + `_relations` (5 UPDATEs) spike-uuid→this-instance-uuid. **Proper fix = ETL should resolve the 5 by BWBR `source_ref` at import (dynamic lookup), or emit all 46 as deterministic uuid5 and drop the BWB random-uuid seeds.** Magic-table columns are snake_cased (`law_ref`, `source_ref`), relations mirror in `_relations` jsonb.

## Field mapping (source → OR schema) — both clean, ZERO schema changes needed
- **tender**: connector transforms only — parse `cpv_codes` text-JSON→array, cast `is_european`/`is_framework` int→bool, format 3 date strings; 27 source cols dropped by design. All required fields satisfiable.
- **requirement**: all 15 cols map, no enum drift (`eis/wens/info/law-eis/law-wens` ⊂ schema enum), FK 100% clean. Critical: connector's deterministic int→UUID for `tenderRef`/`lawArticleRef` must match parent objects.

## Coverage
37 schemas well-scoped. Worth ADDING: `markets`/`market_segments`/`market_sizing` (10-12 rows). Keep SOURCE-ONLY: github firehose (110k issues/32k repos → feeds canonicalFeature), classifier_*/hydra_*/unmapped_* (ETL internals), conduction_deals + app_specs/adrs (internal CRM/planning), django_*/auth_* (infra).

## Scale (OR magic-table locks)
`max_locks_per_transaction`=1024 already (raised after the 3143-table UNION crash). The 4 big loads add only ~4 tables — negligible lock delta. Real risk = a 37-way full-register UNION + row volume (250k rows). Mitigations: batched import, per-schema queries (never implicit 37-way UNION), mandatory pagination, keep 1024 (2048 if global cross-schema search added), load bounded sets first.

## OpenBuild virtual-app scheduling feature — SPECCED + BUILT 2026-07-09 (PRs open)
OpenSpec change `apphost-manifest-schedules` (openregister, kind:code, --strict valid). Manifest `schedules[]` (id, interval XOR cron, allow-listed action, arguments, enabled) → generic OR AppHost `ScheduleReconciler` (`lib/AppHost/Scheduling/`) driven by 60s `ScheduleReconcilerJob` TimedJob → idempotently upserts OpenConnector `job` objects (key `apphost-schedule:{appId}:{scheduleId}`) → existing JobTask/JobService executes. Foundation-owned (NC has no cron API beyond raw TimedJob). Security: closed allow-list map action→vetted jobClass (never manifest FQCN); owner from app, fail-closed; cron via dragonmantank/cron-expression. 30 tests green, new code check:strict clean. **PRs: nextcloud-vue#132 (schedules[] schema+type→beta), openregister#321 (engine→development).** REVIEW-GATED: DI autowiring of the TimedJob not live-verified (no explicit registerService); on-disk apps resolve owner via matching openbuild/application object (fail-closed skip if none). Confirmed decisions: single code spec, interval+cron both, sync-only allow-list, on-disk+virtual, OR-owned sweep (no openbuild change; publish-time hook = future option). **LIVE-VERIFIED end-to-end 2026-07-09** (published spectr w/ manifest schedules[] → reconciled job w/ vetted jobClass + owner userId; idempotent; GC on disable; DI resolves) — DI review-note RESOLVED. Fixes in commit 955a186 (32 tests).

### OR ObjectService::findAll gotchas (found via live verification — evergreen, reusable)
- **BOTH `_rbac:false` AND `_multitenancy:false` → 0 rows** (real OR quirk). Either flag alone (or defaults) returns the full set. System sweep w/ no session: use `_rbac:false` ALONE.
- **findAll default limit ≈ 25** — pass explicit `'limit'` (AppNavigationService uses 1000; a huge 10000 also returned 0 here — use ~1000).
- **findAll returns rendered `ObjectEntity` (JsonSerializable) objects, NOT arrays** — `array_filter($rows,'is_array')` silently drops everything; normalise via `$row->jsonSerialize()`. find() returns ?ObjectEntity; jsonSerialize() puts data props (incl. `manifest`) at top level.
- **OpenBuild virtual app's manifest lives on its production `ApplicationVersion` (schema slug `applicationVersion`), NOT the `application` object** (application.manifest=null). Resolve: application['productionVersion'] (or @self.relations.productionVersion) → find() version → its `manifest`. Mirrors openbuild ManifestResolverService.
- Live-test a TimedJob w/o occ upgrade: insert oc_jobs row (id=max+1, argument='null', argument_hash=md5('null')='37a6259cc0c1dae299a7866489dff0bd'), then `occ background-job:execute <id> --force-execute`. New `custom_apps/<app>/lib/` files autoload via PSR-4 (no upgrade); a NEW vendor pkg does NOT autoload w/o composer dump — but interval-only schedules never call the cron lib, so verify with an interval schedule.

## OpenBuild schedules EDITOR (2026-07-09) — PR openbuild#123 (→development)
Visual editor for manifest `schedules[]` in the page designer. `SchedulesSection.vue` (4th section in PageDesignerHost, mirrors WorkflowAttachmentsSection) + `ScheduleEditDialog.vue` (cadence presets Hourly/Daily/Weekly/Monthly→interval, Custom cron→validated 5-field, Custom interval→seconds; labeled Action select; sync picker w/ free-text fallback; enabled switch; auto kebab id) + `services/manifestValidation/schedules.js`. 45 Vitest specs green. **UI-VERIFIED live** (browser-2, fresh ctx): section renders, dialog authors a schedule (presets, sync free-text fallback since the OR-objects sync list didn't load, validation-gated Save), entry appears in list; UI-authored values flow through reconciler→OC job. Editor reached via app detail → Actions → "Design pages" (builder entry at `/apps/openbuild/builder/{slug}/pages`, history-mode; direct deep-links redirect — must click through). First-visit "Welcome to OpenBuild" tour overlay intercepts clicks → close it first.

### SOLVED (openbuild#124, merged) — page designer now PATCHes the manifest; full editor→reconciler→OC-job loop UI-verified end-to-end on :8080 (author schedule → Save pages persists manifest.schedules[] w/ register preserved → reconciler → apphost-schedule OC job). All 4 PRs merged to development: nc-vue#132, openregister#321, openbuild#123 (editor) + #124 (PATCH fix).

### GOTCHA — OR HTTP object-PUT strips `register`/`schema` when they're ALSO schema data properties (blocks ALL page-designer saves to versioned apps)
PageDesignerHost.save() does `PUT /apps/openregister/api/objects/openbuild/applicationVersion/{uuid}` with `{...version, manifest}`. Returns **400 "The required property (register) is missing"** even though `register` IS in the body — OR consumes top-level `register`/`schema` as ROUTING metadata (which magic table) and strips them, but the `applicationVersion` schema ALSO declares `register` (pattern `^openbuild-…$`) as a REQUIRED data property → re-validation reports it missing. **Reproduced by PUTting the version object UNCHANGED (no schedules)** → pre-existing, NOT schedules-specific; blocks any manifest edit to a versioned app via the editor. Distinct HTTP-layer variant of [[or-object-roundtrip-save-gotchas]]. **FIX SHIPPED (openbuild#124):** don't PUT the whole object — **PATCH just the changed field** (`axios.patch(url, { manifest })`). PATCH merges server-side and leaves `register` (and every untouched field) intact, sidestepping the collision entirely — no OR core change needed. (Root nuance: a schema with a data property named `register` is only saveable via PATCH, not a full-object PUT, on the generic `/api/objects/{register}/{schema}/{id}` endpoint. Current OR development handles PATCH correctly; the older deployed :8080 OR did not — so a stale-instance PATCH may still 400 until the instance's OR is current. A deeper OR fix (re-inject reserved-name data props after routing) remains a nice-to-have but is unneeded now.) NOTE: partial-redeploying OR onto :8080 mixes versions — dev's ObjectService called SaveObject::seedLifecycleFieldOnCreate() which the stale deployed SaveObject lacked (fatal); deploy matching Object/*.php together or refresh the whole app.

## (superseded) original feature recommendation
Virtual apps can't schedule anything — manifest v2 has no `schedules`/`jobs`/`cron` field, and a virtual app ships no `jobClass`. Recommendation: add manifest `schedules[]` + a generic OR AppHost `TimedJob` reconciler that upserts OpenConnector `job` objects (temporal peer of manifest-declared observability/credentials); `action` must be an ALLOW-LISTED generic type (e.g. `openconnector:synchronization`), never a raw class from tenant manifest data. Reuse OC JobTask/JobService execution + credential broker for auth + owner-gating (JobOwnerImpersonator). Cheaper alt if only spectr needs it: hand-author OC `job` objects. See [[nc-debug-loglevel-disk-blowout]], [[spectr-nextcloud-replatform]], [[or-magic-table-union-max-locks]].
