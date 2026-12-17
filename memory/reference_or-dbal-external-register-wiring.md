---
name: or-dbal-external-register-wiring
description: "How to wire an OpenBuild app to a live external Postgres via OR's DBAL virtual-register Source; two gaps found"
metadata:
  node_type: memory
  type: reference
  originSessionId: 46e589a7-4503-4c83-9c38-8b19760e3808
  hub: or-gotchas
  visibility: public
---

OR's **external-DB-as-register** = a `Source` of `type: database` (spec `dbal-virtual-registers`), introspected into a **virtual register** whose schemas mirror the external tables live (no import/copy). Wired spectr OpenBuild → standalone `intelligence-db:5433` on 2026-07-18.

**Recipe (all via OR API on :8080):**
1. `docker network connect conduction-network intelligence-db` — the two containers start on **isolated networks**; without this the nextcloud container can't resolve/reach the external host (TCP_FAIL). Additive/reversible.
2. Mint a credential: `POST /api/credentials` `{name, provider:"generic-basic", secret:<pw>, scope:"organisation"}` → returns UUID. Password is custodied in the CredentialStore, **never** on the source row.
3. `POST /api/sources` `{title, type:"database", authConfig:{driver:"pdo_pgsql", host, port, dbname, user, credential:<uuid>, credentialScope:"organisation"}}`. For `type:database` the controller force-clears `databaseUrl` and reads conn parts from `authConfig` (`DbalConnectionFactory`). Drivers: pdo_mysql/pdo_pgsql/pdo_sqlite.
4. `POST /api/sources/{id}/test-connection` → `{"success":true}`.
5. `POST /api/sources/{id}/introspect` → creates register `db-<sourceuuid>` (idempotent by source). Rename slug via `PUT /api/registers/{id}` `{slug:"spectr-live"}`.
6. Manifest pages bind `register:"spectr-live"`; **schema slug = raw table name dash-separated** (`canonical-features`, NOT underscore — underscore 404s); **column keys = raw snake_case Postgres columns** (`publication_date`, `text_nl`). Reads via `/api/objects/{reg}/{schema-slug}` return live rows.
7. Deploy manifest: `PUT /apps/openbuild/api/applications/{slug}/manifest` with body `{"manifest":{...}}` (must be wrapped under `manifest` key or 400). Renders at `/apps/openbuild/builder/{slug}`. App slug lookup: OR register `openbuild`, schema `application`.

**Two OR gaps found:**
- 🐛 FIXED: `SqlTypeMapper` mapped `bytea` (BINARY/BLOB) → `format:"binary"`, which OR's `PropertyValidatorHandler` rejects → introspection 502s on any table with a bytea column. Changed to `['string', null]`. A partial failed introspect leaves **orphaned schemas** (org-scoped, `schemas_organisation_slug_unique`) not linked to the register → re-run collides; delete the orphan batch first (scope by created timestamp + verify every slug maps to an external table).
- 🐛 FIXED (07-18, **PR ConductionNL/openregister#2026** — bytea fix + aggregate()): **aggregations now support DBAL registers.** Was: `/api/objects/aggregations/.../value|timeseries` → `AggregationRunner` magic-table/`IDBConnection`-only → `{"value":0,"backend":"php-fallback"}` (OpenBuild KPI/chart widgets read 0; list pages were already live). Fix: added `DbalObjectSourceProvider::aggregate()` (count/sum/avg/min/max + categorical groupBy + `date_trunc` time-bucket series, computed live in the external DB, reusing the read path's table/column/filter resolution; Postgres native + MySQL DATE_FORMAT), and `AggregationRunner::runAdhoc()` delegates via `tryDbalAggregation()` before the magic-table paths (provider error → null → empty widget, never 500; RBAC list-gate still applies). Verified live: KPIs (tenders 81950, requirements 157991, …, `backend:dbal-source`) + charts render. ⚠️ Only the ad-hoc endpoints patched (`runAdhoc`), NOT `run()` for named `x-openregister-aggregations` annotations.

🎨 **OpenBuild UX over an external register (spectr audit 07-18, judged vs pipelinq):** (1) KPI stats-blocks clip large values when too narrow — use `gridWidth:4` (3/row), NOT 6/row; nc-vue stats-block also crams the icon against the value. (2) Charts use the **timeseries (date-histogram)** endpoint only — a categorical field yields an empty chart; and a dirty date column (spectr `closing_date` had year-2125/empty-string garbage) breaks the `::timestamptz` cast → empty. (3) Index-page row **"View" navigates to `/{route}/:id`** — dead no-op unless a matching `type:detail` page exists; add one per domain. (4) Detail pages over external objects fire ~26 console errors: **9 integration-tab 500s FIXED** (`ObjectIntegrationsController::index` now returns empty for object-sourced schemas before the throwing `setObject`, **PR #2028**); remaining ~15 are 404 probes (notes/tags/activity/relations/…) + 2 decidesk `useNcFormBox` JS errors — proper fix is OpenBuild CnDetailPage NOT probing NC-native tabs for external read-only objects (frontend/bundle). `setObject()` eagerly loads via MagicMapper and is OUTSIDE guardObjectAccess's try → uncaught 500.

⚠️ **Shared 8080 openregister checkout is churned by concurrent sessions**: a mid-session OR/OpenBuild upgrade put NC in maintenance mode AND `git`-reset the working tree, silently reverting my uncommitted code edits (bind-mounted → live code lost). DB-side work (Source/register/manifest) survived (lives in DB, not code). Lesson: OR code changes must go via a **committed feature branch + PR** (did #2026 in a worktree), never left as working-tree edits on the shared checkout; and re-verify after any upgrade. `docker exec -u root nextcloud chmod 666 <file>` to edit the www-data-owned bind-mounted files, `apachectl graceful` to clear opcache (revalidate_freq=60).

⚠️ `pg_stat_user_tables.n_live_tup` on `intelligence-db` is STALE (shows 0 for 82k-row tables) — use real `COUNT(*)`. See [[spectr-storage-and-hermiq-research-logged]]. Related: [[credential-appside-injection]] (credential custody), [[SPECTR-NEXTCLOUD-PLAN]] (the plan originally used imported magic tables; this pivots to live external).
