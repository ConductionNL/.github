# ADR-103: Nextcloud entities as virtual schemas + inheritance-aware semantic providers

> **Renumbered ADR-049 → ADR-103 on 2026-08-26.** `ADR-049` was claimed by two
> documents at once. It stays with [Declarative Widget Vocabulary](adr-049-declarative-widget-vocabulary.md), which is what the
> fleet's citations overwhelmingly mean by "ADR-049"; this document moved to the
> next free number. Existing citations reading "ADR-049" that intend *this*
> document were already ambiguous and are not rewritten — 1,640 files across 20
> repositories cite the duplicated numbers, and each citation needs reading to
> know which document it means. This note is how such a citation is resolved.

## Status
Proposed

> Proposed 2026-07-04. Companion to ADR-048 (cross-app semantic references) and
> ADR-019 (integration registry); reuses the existing object-source-provider
> mechanism. Implemented by the OpenRegister change
> `virtual-schema-semantic-providers`.

## Date
2026-07-04 (proposed)

## Context

ADR-048 lets a schema property reference "an object of schema.org type B" and
resolves to any installed schema whose implemented-types contain B. Three gaps
surfaced once it shipped:

1. **Nextcloud-native entities can't be referenced.** The richest providers of
   common types are Nextcloud itself — a **User** is a `schema.org/Person`, a
   **Group** an `Organization`, a **Contact** a `Person`, a **Calendar event** an
   `Event`, a **File** a `DigitalDocument`. None are OpenRegister schemas, so
   ADR-048 can't resolve to them. In particular OR ships **no** native
   `organisation` schema, yet leaf apps (opencatalogi, softwarecatalog, pipelinq)
   each redefine one — duplication with no canonical home.
2. **Schema inheritance doesn't carry semantics.** OR has real `allOf`
   inheritance (a child inherits a parent's properties + required), but the
   semantic marker (`x-schema-org`/`implements`) is NOT inherited — a schema that
   extends a "Person" schema is invisible to a `schema.org/Person` reference.
3. **No "which NC entity is which schema.org type" knowledge exists** anywhere in
   the fleet.

The design principle from ADR-048 stands and is reinforced here: you reference a
**type**, not an app or a schema; there may be many implementations of a type,
including ones **we don't build**; we only prevent duplication **within our own
apps**. This ADR adds the always-present, Nextcloud-native providers so a type
almost always resolves to *something*, and makes inheritance complementary.

## Decision

### 1. A Nextcloud app's entities are exposed as read-only virtual schemas

Reuse OR's existing **object-source-provider** mechanism (`x-openregister-object-source`,
`ObjectSourceProvider`, `ObjectSourceRegistry`, read-path delegation in
`GetObject`/`paginateObjectSource`; reference impl `CalDavVtodoObjectSourceProvider`).
An app's entity type is modelled as:

- a **virtual register** whose `application` is the owning app id (`app = register`),
- a **virtual schema** carrying `x-openregister-object-source.provider = "<id>"`
  **and** a schema-level `x-schema-org` marker,
- an **`ObjectSourceProvider`** that lists/reads the entity live from the app's
  own API (read-only; writes rejected; RBAC via the app's own scoping).

Because a virtual schema is a normal `Schema` row, it is enumerated by
`SchemaMapper::findAll()` and therefore **already discoverable by the ADR-048
resolver with no resolver change**. The ADR-048 app-enabled gate already makes a
virtual schema vanish when its backing app is disabled.

### 2. OpenRegister ships an always-available Directory register

OR itself seeds a virtual **Directory** register (`application: openregister`,
always enabled) with `nc-user` (`schema:Person`) and `nc-group`
(`schema:Organization`) backed by read-only `IUserManager` / `IGroupManager`
providers. Result: **every instance has a Person and an Organization provider**
with no third-party app. Leaf `organization`/`Payee` copies become *optional
richer adherers*; the ADR-048 tie-break + `referenceSemanticApp` hint prefer the
richer one (shillinq Payee) when installed. Honest boundary (ADR-022): OR owns
the **thin canonical identity**; a specialised master (Payee's procurement
chain) stays in its home app.

### 3. Implemented-types are inheritance-aware

A schema's implemented types become the **union of its own markers and all
`allOf` ancestors' markers** (a child may add more, never removes). One change in
the implemented-types computation walks the `allOf` chain (with the existing
circular-ref guard). Purely additive: a schema without `allOf` is unchanged.

### 4. The NC-entity → schema.org map is seed data, not a code path

The "which NC entity is which schema.org type" table (User→Person,
Group→Organization, Contact→Person, Event→Event, File→DigitalDocument,
Deck→Action, Talk→Conversation, Tasks→Action, …) lives as a hardcoded seed
constant that **materialises virtual schemas** (§1). It does NOT add a second
resolution branch — every provider flows through the single
`getImplementedTypes` → `resolveSchemaByImplements` path.

## Consequences

### Positive
- Nextcloud-native entities become first-class semantic providers; a reference to
  a common type almost always resolves.
- `organization` gets a canonical, always-present home (NC Group) without
  importing a leaf app's master into core.
- Extension becomes complementary to ADR-048 (extend "Person", still resolve as
  Person).
- Zero new resolution machinery — reuses object-source + integration-registry +
  the ADR-048 resolver.

### Negative / risks
- More adherers per common type ⇒ more WARN-logged multi-provider picks; mitigated
  by the `referenceSemanticApp` hint and (future) preferred-provider ordering.
- Object-source providers are read-only; referencing a virtual object is a
  read/pick only (consistent with ADR-048 non-goals).
- Per-entity providers must respect the source app's RBAC (the CalDAV reference
  provider's user-scoping is the pattern).

### Migration
- Pure addition; existing schemas/resolution unchanged.
- First slice: Directory register (nc-user/nc-group) + the `allOf` inheritance
  union. Contacts/Calendar/Files providers and the leaf `organization` physical
  dedup follow behind the now-stable URIs.

## Companion ADRs
- **ADR-048** — cross-app semantic references (the resolver this feeds).
- **ADR-019** — integration registry (its NC-entity read providers are the
  natural source for the object-source providers).
- **ADR-022** — apps consume OR abstractions (OR owns thin identity, not masters).
- **ADR-011** — schema.org-first vocabulary.

## Implementation reference
- OpenRegister change: `openspec/changes/virtual-schema-semantic-providers/`.
- Reuse: `lib/Service/ObjectSource/*`, `lib/Service/Object/GetObject.php`,
  `lib/Service/ObjectService.php::paginateObjectSource`,
  `lib/Service/JsonLd/JsonLdContextService.php::getImplementedTypes` (allOf walk),
  `lib/Db/SchemaMapper.php::resolveAllOf`.
