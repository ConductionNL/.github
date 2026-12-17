---
name: kcc-schemaorg-consolidation-2026-07-12
description: "Procest's Dutch KCC model is a DUPLICATE of pipelinq's schema.org one — and violates pipelinq's own ADR-001. 5-spec chain; spec 1 merged as pipelinq PR #375 (awaiting CI)."
metadata:
  node_type: memory
  type: project
  originSessionId: bed7efe5-00c3-4604-b0a3-a5f34c05c853
  hub: hub_programmes
  visibility: public
---

**The reframing (2026-07-12).** Procest carries a Dutch-named KCC (contact-centre) model — `Contactmoment`, `Belplan`, `Doorverbinding`, `Klant Sentiment`, `Specialist Beschikbaarheid`, and a `Complaint` with `klachtnummer`/`klager`/`ontvangstkanaal`. **Pipelinq ALREADY implements the same surface in schema.org, in English**, with `ContactmomentController` / `KccWerkplekController` / `CallbackController` / `RoutingController` and *done* specs (`contactmomenten`, `kcc-werkplek`, `klachtenregistratie`, `callback-management`).

So it is a **DUPLICATE, not a misfiling** — and **pipelinq's own ADR-001 ("International First, Dutch API Mapping Layer", accepted 2026-03-19) already legislates the rule**: schema.org storage, English properties, Dutch APIs from a mapping layer that "MUST NOT pollute the core data model". This is *conformance* work, not a new decision. Procest violated an existing ADR.

**Don't invent a mapping layer** — OpenRegister already has one: `lib/Db/Mapping.php` + `lib/Service/MappingService.php` (`executeMapping()`, sandboxed Twig over dot-notation, compiled-template cache) + `MappingsController` (`POST api/mappings/test` dry-runs a recipe). Reject the register's `components.mappings` block — `ConfigurationService` routes it to **OpenConnector** and only `if (hasOpenConnector())`.

**The 5-spec chain** (in pipelinq/openspec):
1. `kcc-schemaorg-consolidation` — **DONE, PR #375** (merged? check). Adds 8 schemas, merges kccAgent+specialistBeschikbaarheid→`agentProfile` and callbackRequest→`task`, re-types `complaint`, anglicises zero-row enums, 24 seeds.
2. `kcc-task-enum-migration` (code) — `task` enums + Repair step for the Dutch-valued rows.
3. `kcc-contactmoment-slug-rename` (code) — `contactmoment`→`contactMoment` + ~12 reference sites.
4. `kcc-dutch-mapping-layer` (code) — the Dutch/ZGW seam via OR's `MappingService`.
5. `kcc-procest-retirement` (code) — delete procest's duplicate: ~40 sites (6 controllers, **12 services — `ContactMomentService` and `BelplanRoutingService` each exist TWICE**, in `Service/` and `Service/Kcc/`; 7 Vue views; 12 test files; 2 postman collections; 3 n8n workflows).

**Gotchas worth keeping:**
- **A slug rename is metadata-only.** Objects bind to schema by **numeric id** (`_schema='74'`), and magic tables are **id-named** (`oc_openregister_table_{regId}_{schemaId}`). A slug is in no table name and no FK — renaming it cannot orphan an object. Guard anyway: after import assert exactly ONE schema row and that it kept its id; never `force=true`.
- **Zero rows makes the DATA migration free; it does NOT make the CODE migration disappear.** Anglicising a zero-row enum still moves every literal that keys on it (`ReportingService`, `ContactmomentQuickLog.vue` — a *write* path — `complaintStatus.js`, …). That is why spec 1 is `kind: code`, not `config`.
- **`x-openregister-calculations` cannot do working-day arithmetic.** `CalculationEvaluator`'s only date operator is `dateAdd` (days|weeks|months|years / ISO duration) — no working-day unit, no holiday calendar, no day-of-week operator. So Awb deadlines (+5 working days) can't be declarative today.
- `schema:ComplainAction` **does not exist** in schema.org (pipelinq's `complaint` description claimed it). A complaint models as `schema:CommunicateAction`.

⚠️ **LIVE HAZARD, not caused by this work:** the `task` slug is collided across **pipelinq / procest / planix onto ONE schema row (id 74)**, and their magic tables have **drifted** — `oc_openregister_table_19_74` (planix) has `project`/`zaak_uuid` columns pipelinq's `task` never declared. Textbook [[or-cross-app-schema-slug-collision]], live, across three apps. Not fixed; needs an issue.
