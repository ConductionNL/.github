---
name: spectr-appdetail-competitive-widgets
description: Spectr AppDetail — competing-products/features/market widgets; the competitive model already exists in intelligence-db under different names
metadata:
  node_type: memory
  type: reference
  originSessionId: 77f464f5-fc3a-4a28-8a74-cd276288495d
  modified: 2026-07-23T10:10:40.125Z
  hub: hub_patterns-research-and-reasoning
  visibility: public
---

Spectr AppDetail page (`/apps/openbuild/builder/spectr/apps/:id`) got 3 manifest widgets + KPIs (2026-07-23): **Competing products**, **Features & competitor coverage**, **Market size (TAM/SAM/SOM)**. Pure OpenBuild manifest, no custom widgets, via [[or-dbal-query-backed-schema-and-snakecase-filter]] query-backed schemas.

🔑 **The "archetype/paragon + feature-gap + per-app-competitors" model the user asked for ALREADY EXISTS in intelligence-db (source of the `spectr-live` register 2479), just named differently — don't rebuild it:**
- `market_segments` (12, the vertical taxonomy) + `software_categories` (64, CPV→GEMMA→`conduction_product`) = the "standard app-kind list"; `category_features` (442, has `spec_layer` core/abstract) = canonical features per category.
- **`competitor_apps`** (1592 rows; hrmq→31, decidesk→175) = per-app competitor junction (`competitor_id, app_slug, relevance`).
- `canonical_features` (38k; `app_slug`, `competitor_coverage`, **`provided_by`** = app/openregister/nextcloud-vue/nextcloud = "how we have it: app vs core/abstract"), `app_feature_decisions` (status), `coverage_candidates` (gap/discovery).
- `competitor_pricing` (204, `monthly_eur_per_user`), `competitors.organization_id`→`organizations` (owner), `competitors.estimated_users`.
- **`market_sizing_estimates`** (app_slug, tam/sam/som_eur, method, confidence) — was near-empty; generator = `concurrentie-analyse/scripts/compute_market_sizing.py` (tender_derived: Σ app-relevant `tenders.contract_value` 24mo /2 = TAM via `tender_app_relevance`; SAM=×served-country frac; SOM=×10%). Ingested for 23 apps 2026-07-23.

View schemas + ingest SQL captured in `spectr/views/` (01–04 + README). Register 2479 schemas link via `oc_openregister_registers.schemas` JSON array of ids; schema config lives in `configuration->'x-openregister-object-source'`.

🔥 **Gotcha — `@object.<field>` filter tokens do NOT resolve at fetch time in the OpenBuild runtime** (CnDetailPage populates `cnObjectContext.object` only after the object loads; `CnSummaryAggregates` never resolves object tokens). `object-list`/`summaryAggregates` widgets that filter by `@object.slug` silently never fire (blocked as unresolved). **Fix: filter by `@objectId`** (the route param, always resolved) — so the views expose `app_id` (=`apps.id`, joined on slug) and widgets use `filter:{app_id:"@objectId"}`. resolveFilterTokens.js DOES support `@object.<field>`, but only when the context object is present — not reliable here.

⚠️ Toggling `occ maintenance:mode` on this shared instance re-runs the version check and can flip NC into needsDbUpgrade (a latent procest 0.3.1→0.3.3 upgrade) → serves the upgrade page → ALL API 503. Recovery: `occ upgrade` (single, not concurrent) then `maintenance:mode --off`. See [[concurrent-goal-sessions-share-one-instance]]. Opcache on dev auto-revalidates — DON'T toggle maintenance just to flush it.
