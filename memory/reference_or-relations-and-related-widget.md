---
name: or-relations-and-related-widget
description: How OR relation endpoints + nc-vue Related widget fit (and why they show nothing on shillinq); 3 planned changes
metadata:
  node_type: memory
  type: reference
  originSessionId: d9706059-046f-402b-be55-93b9eadeb61f
  hub: hub_patterns-openregister-and-ui
  visibility: public
---

Deep-dive 2026-06-24: the nc-vue "Related" widget and OpenRegister relations.

## OR relation endpoints (all exist, return 200)
On `/apps/openregister/api/objects/{register}/{schema}/{id}/`:
- `/relations` — aggregated LEAF content grouped `{notes,tasks,emails,events,contacts,deck}`, each `{results,total}`; `?view=timeline` flattens chronologically. Separate mechanism from object-graph relations — populated by LINKING NC entities, not from the relations field.
- `/uses`, `/used` — object-to-object graph, `{results,total,limit,offset}`. **Resolve ONLY object UUIDs** found in `@self.relations` against magic tables (RelationHandler::getUses/getUsedBy). `getUses` LOGS caught exceptions then returns the same empty shape — empty ≠ guaranteed "no relations".
- `/files`, `/contracts` — `{results,total,...}`. `/integrations/{integrationId}` → `{items,total,nextCursor}` (per-app linked items; base `/integrations` 404s without id).

## Why related-objects show NOTHING on shillinq (two root causes)
1. **OR isReference() over-matches** (lib/Service/Object/SaveObjects.php ~2404-2442): catch-all at ~L2430 treats any ≥8-char string with a hyphen/underscore & no spaces as a reference, so `@self.relations` fills with scalars (dates `2026-05-20`, enums `bank_transfer`, codes `NL-KVK-...`, invoice numbers). `getUses` then can't resolve them to UUIDs → empty. Only the SaveObjects copy is loose; **BulkRelationHandler::scanForRelations is already tight**; RelationCascadeHandler has its own variant.
2. **shillinq models all links as scalar business keys** — ZERO `$ref`/`inversedBy`/`objectConfiguration` across 80+ schemas in lib/Settings/shillinq_register.json. `ARInvoice.customerId="DEMO-C1"` is a business key, not a CustomerMaster UUID. So no graph to traverse.

Also: a schema can carry a DESCRIPTIVE `x-openregister-relations` block (ARInvoice has one) that the `/uses`//`used` graph does NOT read — different from the resolved `@self.relations` field. CustomerMaster already has a `contactRef` field (hook toward NC-contact, the [[contact-is-nextcloud-entity]] rule).

## nc-vue Related widget (CnRelatedObjectsWidget)
Built-in `related` widget; 3 flat `<ul>` sections: Objects (store.fetchUses/Used/Contracts), Files (store.fetchFiles), "Linked apps". **Linked apps = STATIC client integration registry** (window.OCA.OpenRegister.integrations via useIntegrationRegistry) that only `$emit('open-integration')` → opens the sidebar tab; never fetches the actual items, never calls OR `/relations`. Objects/Files need the store built with `relationsPlugin()`+`filesPlugin()` (createObjectStore) — shillinq's hand-rolled `defineStore('object')` has neither, so those sections render empty.

## Three planned OpenSpec changes (all PLAN-ONLY, validate --strict)
- nextcloud-vue `cn-related-widget-tabbed` (code) — tabbed self-fetching widget; reads register/schema from `@self`, calls OR directly; store path deprecated behind `layout="list"`; modifies cap `manifest-detail-related-and-aggregates`.
- openregister `tighten-relation-detection-heuristic` (code) — consolidate to one shared RelationDetector; only UUID/prefixed-UUID/URL/schema-declared refs recorded; no backfill, defer getUses error-surfacing. Cap `object-lifecycle`. NOTE branched off `fix/deck-getdefault-method` (untracked GDPR work present), NOT development — rebase before PR.
- shillinq `model-or-references-pilot` (config) — pilot real `$ref`+`inversedBy` on TWO clusters: GL graph (GLLine→GLTransaction→Account) + ARInvoice→CustomerMaster; re-seed with UUID cross-refs (zero ARInvoice/CustomerMaster objects currently seeded); live business-key→UUID migration deferred to a `kind:code` chain. New cap `declarative-object-references`.

Addendum (c16bbb9a): OpenRegister `/uses` and `/used` return `@self.schema` as the numeric schema id (documented), and `@self.name` is the uuid when a schema has no name field; nc-vue `CnRelatedObjectsWidget.toObjectRow` showed bare numbers. Fixed in nextcloud-vue 2.59.0 (#1300): names people by givenName/familyName and resolves each schema id once per page via cached `GET /api/schemas/{id}`.
