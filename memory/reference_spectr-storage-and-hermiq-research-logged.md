---
name: spectr-storage-and-hermiq-research-logged
description: "Log research to the specter intelligence POSTGRES (intelligence-db:5433), NOT the NC spectr app register 2444 — plus counting gotchas that burned me twice"
metadata:
  node_type: memory
  type: reference
  originSessionId: 697f3ca4-57d0-421c-9de3-1291eca2eea4
  modified: 2026-07-23T15:58:21.588Z
  hub: hub_patterns-research-and-reasoning
  visibility: public
---

🔥 **UPDATED 2026-07-23: user explicitly clarified "log to the spectr database
(the separate one, on the spectr app, in magic tables)" = the NC spectr app in
OpenBuild → register 2444 magic tables.** That register has proper schemas
(app 4395, canonicalFeature 4374, competitor 4378, competitorFeature 4379,
insight 4401, ecosystemGap 4385, externalSource 4399, userStory 4398,
customerJourney 4397, law 4389/4390, stakeholder 4396). Write via OR API so
_uuid/facets are handled; link via `app_ref` = app object UUID (create the app
row first if missing — 2026-07-23 only doriath+decidesk existed).
The intelligence POSTGRES below remains the store the `specter-*` skills read.
Three stores exist; ASK/confirm which one when ambiguous.

1. ✅ **THE Specter DB — source of truth.** Container `intelligence-db`
   (`localhost:5433`, db `intelligence`, user `specter`, pw from the concurrentie-analyse env file;
   see `concurrentie-analyse/scripts/db.py`, used by 10 `specter-*`/`tender-*`/
   `ecosystem-*` skills). Owned by **`concurrentie-analyse/`** = the "specter
   application". Scale 07-2026: **54 apps, 1 427 competitors, 38 425
   `canonical_features`, 1 006 `insights`.** No host `psql` — use
   `docker exec intelligence-db psql -U specter -d intelligence`.
2. ❌ **NC spectr app register 2444** (magic tables) — a *product*, bootstrapped
   from repo JSON (`spectr/bootstrap/build_bundle.py`). **Nothing syncs
   postgres → NC.** Research written here is invisible to every specter skill.
3. ❌ **`concurrentie-analyse/intelligence.db`** (sqlite, 22 security-scanner
   competitors) — legacy pre-postgres leftover. Stale; ignore.

## Its real schema conventions (mismatching these = silent corruption)
- `canonical_features.demand_score` = **evidence/mention COUNT** (double, 0–15 484;
  hermiq avg 32) — **NOT** a 0–1 score. Inserting `0.95` reads as ~zero demand.
- `canonical_features.priority` = **MoSCoW** (`must/should/could/wont`), not high/med/low.
- `insights.app_id` = the app **slug** (`'hermiq'`), NOT the numeric `apps.id`.
  Querying `app_id::text='69'` returns 0 and looks like "no insights exist".
- `competitors.slug` is UNIQUE; `market_segment_slug` is an **FK to `market_segments`**,
  which is a *sector* taxonomy (healthcare/finance/defense…), **not** a product
  category — that's why agent-orchestration rows leave it null.

## ⚠️ Two counting traps that made me report false facts
- **`pg_stat_user_tables.n_live_tup` is an ESTIMATE.** It told me register 2444 held
  53 rows ("empty shell, all mine"); `count(*)` showed **224**. I "corrected" a
  correct earlier statement into a wrong one. **Always `count(*)`.**
- **OpenRegister DELETE is a SOFT delete** → HTTP 204 but the row stays in the magic
  table with a `_deleted` JSON payload (trash). Every count/compare must filter
  `WHERE _deleted IS NULL`, or trashed rows inflate totals.

Magic tables: `oc_openregister_table_<registerId>_<schemaId>` in
`conduction-postgres -U oc_admin -d nextcloud`; join `oc_openregister_schemas` on the
**5th** `_`-segment (4th = register id). This is why `oc_openregister_objects` reads 0.

## What happened 2026-07-15/16 (don't repeat)
Wrote 52 hermiq research objects into store #2. On reconciliation **51 of 52 were
redundant** — the real DB already had **936 hermiq canonical_features** (MoSCoW-scored,
07-12) and **82 evidence-backed insights** that strictly dominated my 6 (mine had
`evidence=NULL`). All 22 "new" features were already covered under descriptive slugs
(`agent-guardrails` → `configure-guardrails-and-review-cycles-per-client [must]`).
**Slug-matching is a weak novelty test — check concepts, not slugs.** Net additive:
**1 row** (`LangChain`, id 1485). The 53 NC rows were then deleted.

🔥 **Other waves made the same mistake and one holds UNIQUE data:** register 2444 also
holds `hrmq-*` (**97 features + 14 insights + 11 competitors**), `deepdive-2026-07-11-*`
(18 competitors/16 features/10 insights), `seed-*` (3). The real DB has **0 hrmq
canonical_features** → **those 97 exist ONLY in NC and would be lost if deleted**
(they use a bespoke `P0-abstraction/P1/P2-leaf…` priority vocab + 1–10 demand scale,
so they need translation, not a copy). NC-only competitors: hrmq → AFAS, Empleados,
Horilla, Krip, Nmbrs (Visma); deepdive → Airtable, Bubble, Glide, Lowcoder,
Microsoft Power Apps, Softr. **Migrate before any cleanup.**

See [[or-magic-table-scan-n1]], [[or-app-register-config-and-magic-tables]].
