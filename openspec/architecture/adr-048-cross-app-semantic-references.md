# ADR-048: Cross-app object references resolve by canonical semantic type

## Status
Proposed

> Proposed 2026-07-03. Companion to ADR-019 (Integration Registry) and an
> instance of ADR-022 (apps consume OR abstractions). Implemented by the
> OpenRegister change `cross-app-semantic-references`.

## Date
2026-07-03 (proposed)

## Context

Conduction apps are single-purpose and independently installable: pipelinq
(sales CRM), shillinq (bookkeeping/finance), decidesk, procest, opencatalogi,
etc. They share the OpenRegister object foundation and the
`@conduction/nextcloud-vue` render layer, but each ships and owns its own
schemas.

Real workflows cross app boundaries. A concrete driver: a pipelinq `product`
wants a **buy cost + vendor** — but "vendor / supplier" is a procurement master
that **shillinq already owns end-to-end** (its `Payee` schema plus the
PurchaseOrder → SupplierInvoice → 3-way-match → VendorPerformance chain). We do
NOT want to duplicate a vendor master in pipelinq (the mistake we just removed —
pipelinq's `supplier` schema was a thin, redundant subset of shillinq's Payee).
We want pipelinq's product to **reference** the vendor that lives in shillinq —
*if shillinq is installed* — and degrade gracefully when it is not, because
pipelinq must still run standalone.

Today OR references (`$ref`, `referenceType`) are keyed to a **specific schema
identity** (slug/id) or a **specific integration id string**. Neither expresses
"a reference to *any* object of KIND X, provided by *whatever* app happens to
supply it." A pipelinq schema literally cannot name shillinq's Payee without
hard-coupling to shillinq's slug and existence.

## Decision

Cross-app object references are declared and resolved by a **canonical semantic
type URI**, not by an app id or a concrete schema slug.

### 1. A schema advertises what it *is* by semantic type — reuse `jsonld.type`

A schema declares the canonical type it implements via its existing,
already-validated, already-serialized `configuration.jsonld.type` field
(read by `JsonLdContextService`, serialized as the object's `@type`, mandated as
schema.org-first by **ADR-011**). We do **not** invent a parallel `x-implements`
keyword that would drift from `@type`.

- Prefer a **schema.org** URI: `https://schema.org/Organization` for a
  vendor/supplier/customer party.
- Fall back to a **Conduction canonical** URI under the existing OR namespace
  (`https://openregister.app/ns#Vendor`) only when no schema.org type fits.
- A schema MAY advertise **multiple** capability URIs via
  `configuration.implements: ["<uri>", ...]`, which defaults to
  `[jsonld.type]` so the primary `@type` stays single-valued.

### 2. A property references a semantic type, not a schema

A schema property references cross-app objects by KIND:

```jsonc
"vendor": {
  "title": "Vendor",
  "type": "string", "format": "uuid",
  "referenceSemanticType": "https://schema.org/Organization"
}
```

This is the semantic sibling of ADR-019's `referenceType` (which names an
integration id). The value stored is still the referenced object's UUID.

### 3. Resolution is null-safe across all installed schemas

A resolver enumerates every installed schema (already cross-register via
`SchemaMapper::findAll()`) and returns the one whose `jsonld.type` /
`implements` matches the URI — or **`null`** when none is installed. Null is the
standalone-safe answer, never an exception. An app that references a semantic
type no other installed app provides keeps working; the field is simply
unfillable.

### 4. Absent provider degrades to a disabled, explained field

When no installed schema implements a property's `referenceSemanticType`, the
generated form renders the field **disabled with a mouse-over tooltip**
("The app that provides <Type> isn't installed"), reusing the
`resolveProviderAvailability` reason-codes and the "{App} not available" copy
already shipped for integration widgets — instead of today's silent fallback to
a plain editable input.

## Consequences

### Positive
- Apps stay decoupled and independently installable; cross-app data links become
  declarative and optional.
- One source of truth per concept (vendor master lives only in shillinq),
  upholding ADR-022.
- Additive and backward-compatible: an extension of ADR-019's reference
  mechanism reusing the semantic layer (ADR-011) and availability engine.
- Any future app can satisfy an existing reference simply by declaring the same
  `jsonld.type` — no coordination with the consuming app.

### Negative / risks
- Ambiguity when **several** installed schemas implement the same URI
  (e.g. two apps expose `schema.org/Organization`). Requires a deterministic
  tie-break (see the OR change: prefer same-register, then a configurable
  preferred-provider, then first by slug) and a way for a consumer to narrow by
  a secondary marker.
- Semantic URIs must be governed so apps agree on meaning; schema.org-first
  (ADR-011) plus a small Conduction canonical vocabulary mitigates drift.
- A whole-schema scan for resolution; mitigated by request-scoped caching
  (mirroring `JsonLdContextService`/`RegisterResolverService`).

### Migration
- Pure addition; no existing `$ref`/`referenceType` usage changes.
- First adopter: pipelinq `product.vendor` + `buyCost` referencing
  shillinq `Payee` (`jsonld.type: https://schema.org/Organization`).

## Companion ADR
- **ADR-019** (Integration Registry) — the reference/registry mechanism this
  extends from app-id keys to semantic-type keys.
- **ADR-011** (Schema Standards) — mandates schema.org vocabulary; supplies the
  `jsonld.type` marker reused here.
- **ADR-022** (Apps consume OR abstractions) — the "one home per concept"
  principle this enforces across app boundaries.

## Implementation reference
- OpenRegister change: `openregister/openspec/changes/cross-app-semantic-references/`.

## References
- `openregister/lib/Service/JsonLd/JsonLdContextService.php` — `jsonld.type` read/validate.
- `openregister/lib/Service/Integration/PropertyReferenceTypeValidator.php` — validator to mirror.
- `openregister/lib/Db/SchemaMapper.php` — cross-register schema enumeration.
- `nextcloud-vue/src/components/CnFormDialog/CnFormDialog.vue`,
  `nextcloud-vue/src/components/CnIntegrationWidget/availability.js` — form degradation + reason-codes.
