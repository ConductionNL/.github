---
name: or-dbal-query-backed-schema-and-snakecase-filter
description: OpenRegister DBAL external-register — two changes (2026-07-23) — query-backed virtual schemas (view-of-tables) + snake_case filter fix
metadata:
  node_type: memory
  type: reference
  originSessionId: 77f464f5-fc3a-4a28-8a74-cd276288495d
  modified: 2026-07-23T10:10:09.171Z
  hub: or-gotchas
  visibility: public
---

Two OpenRegister DBAL object-source changes landed 2026-07-23 (working tree on `openregister` dev, live-verified against the `spectr-live` register; NOT yet committed).

**OR-1 — snake_case field filters were silently dropped on external DBAL registers.** Root cause: `SearchQueryHandler::buildSearchQuery` STEP 1 un-mangles PHP's dot→underscore (`@self.register`→`@self_register`) by splitting **every** `_`-containing param key into a nested array — which corrupted real snake_case columns (`product_line`→`['product']['line']`, `app_slug`, `competitor_id`), so the filter never reached the provider. `?filters[product_line]=x` worked (nested syntax) but `?product_line=x` (what `CnObjectListWidget` sends) didn't. Fix: added `schemaHasObjectSource()` (via injected `SchemaMapper`); for object-source schemas the STEP-1 split now runs only on `@…` keys, keeping snake_case columns literal. Magic-table schemas (nested JSON filters like `person_address_street`→`person`) unchanged. Test: `tests/Unit/Service/Object/SearchQueryHandlerObjectSourceFilterTest.php`. 🔑 no-underscore columns always worked; only snake_case broke.

**OR-2 — query-backed virtual schema ("create a view of tables as tables" = OR functionality).** OR already introspects DB **views** as read-only schemas (`DatabaseIntrospectionService::listViews()` → `isView`), but could not DEFINE one. Added: a schema's object-source `config.query` (a SELECT/join) makes `DbalObjectSourceProvider` read from a derived table — `SELECT <props> FROM (<query>) or_src WHERE <pushed-down filters>` — via new `isQueryBacked()` + `fromExpression()`, wired into `findAll`/`find`/`count`/`aggregate`; write path rejects it like a view. The view definition lives in OR config, not the foreign DB. Schema `properties` must list the query's output columns (drives SELECT + filter/sort allowlist). `idColumn` must be an output column. Shape:
`"x-openregister-object-source":{"provider":"dbal-source","readOnly":true,"config":{"sourceId":"<uuid>","idColumn":"id","query":"SELECT … FROM a JOIN b …"}}`

Files: `lib/Service/Object/SearchQueryHandler.php`, `lib/Service/ObjectSource/DbalObjectSourceProvider.php`. Editing OR files: they're `www-data`-owned + bind-mounted from the checkout → `docker exec nextcloud chown 1000:1000 <file>`, Edit, `chown www-data:www-data` back. Opcache auto-revalidates on dev (no restart needed). See [[or-dbal-external-register-wiring]], [[spectr-appdetail-competitive-widgets]].
