---
name: softwarecatalog-activation-flow-and-schema-rbac-2026-01
description: "Softwarecatalog rules Ruben set in January 2026: organisation registration and activation to users, which group reads which schema (gebruik, koppeling, module), and how GEMMA and CSV data load"
metadata:
  type: reference
  node_type: memory
  hub: hub_business
  harvested_from: prompts-2026-01.md
  visibility: public
---

**Registration to user (2026-01-11 to 2026-01-28).** Anyone POSTs an organisatie with nested
`contactpersonen` to `/api/objects/voorzieningen/organisatie` (public create). Each contact becomes
its own object in its own magic table (one-sided `inversedBy`). The new organisatie sits under the
default organisation. An admin then PATCHes `status: "Actief"` (PATCH, not a full PUT; POST first,
PATCH after). A softwarecatalog event subscriber then creates the Nextcloud organisation with the SAME
uuid as the organisatie object and a user per contact. After activation, `_organisation` of the
organisatie and its contacts becomes the organisatie uuid and `owner` becomes the contact's user (2026-01-21).
Only the admin group may change organisatie `status`; `rollen` on contactpersoon is editable only by gebruik-beheerder or admin (2026-01-28).
Do not give new users the organisatie-beheerder / organisaties-beheerder groups (2026-01-26).

**Who reads what (2026-01-20 to 2026-01-27).**
- organisatie: always public. module/applicatie and contactpersoon: public when `geregistreerdDoor`
  is `Leverancier`, otherwise gebruik-beheerder.
- gebruik and koppeling: not public. gebruik-beheerder reads all of them; aanbod-beheerder only when its
  active organisation owns the object (`_organisation`) or equals `aanbieder`. The softwarecatalog `gebruik`
  endpoint returns empty results to anonymous callers, not a 401.
- gebruik's internal note property: readable and editable only by the owning organisation.
- Read public: all AMEF schemas (element, view, model, relation, property-definition), compliancy,
  beoordeling, moduleVersie and every opencatalogi schema.
- Conflict to know about: the 2026-07-23 deep-dive filed gebruik-beheerder's cross-organisation koppeling reads as
  live-exploitable (sc#379). In January that was Ruben's intended rule. Ask him before "fixing" it.

**Data.** One CSV per schema in `softwarecatalog/data`, plus the AMEF file `GEMMA release.xml` loaded through the
softwarecatalog archimate import API. Order on a fresh stack: activate openregister, opencatalogi, softwarecatalog,
then AMEF, then the CSVs. Imports create objects whose relations point at objects later in the file (2026-01-12),
and relations must accept GEMMA's non-RFC ids such as `id-7dce...` (2026-01-25). Generic `type` properties were
copied to specific ones (`dienstType`, `organisatieType`) for facets; forms keep sending `type` and the specific field defaults from it (2026-01-18, 2026-01-28).

Related: [[organisations-profiles]], a private note, a private note, [[or-rbac-and-multitenancy-intent-2026-01]]
