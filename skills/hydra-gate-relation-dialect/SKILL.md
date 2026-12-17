---
name: hydra-gate-relation-dialect
description: Enforce the ONE canonical OpenRegister relation dialect (ADR-062 rules 6/7/10) on every changed register file (`lib/Settings/*register*.json`, `lib/Settings/register.d/*.json`). A relation is a schema PROPERTY carrying `type:string` (or array `items`), `format:uuid` and `$ref:{schemaKey}` (same register set); `x-relation-filter` rides on that same property. Bespoke per-schema dialects are banned. Observed 2026-07-08 across the fleet detail-page redesign, on decidesk, scholiq and procest. Catches — the banned dialect; relation-shaped properties missing `$ref`; misplaced or inert `x-relation-filter`; bad filter tokens; rule-10 frozen `readOnly` status fields; and `$ref` targets that do not resolve. Each is explained in full below. Diff-scoped per ADR-020, so legacy debt never blocks an unrelated PR. Gate 31 in `scripts/run-hydra-gates.sh`. Invoked by the builder before push, by the reviewer's mandatory mechanical block, and by the fixer during retry.
metadata:
  category: Hydra pipeline gate
  tags: [hydra, mechanical-gate, schema, openregister, relations, adr-062]
---

## Purpose

ADR-062 rule 7 makes exactly one relation dialect legal fleet-wide: a relation
is a schema **property** carrying `"type": "string"` (or array `items`),
`"format": "uuid"`, and `"$ref": "<schemaKey>"` pointing at another schema in
the same register set. `x-relation-filter` (rule 6, picker scoping) rides on
the same property. That is the whole contract. The shared nextcloud-vue widgets
(name resolution, object picker, `x-relation-filter` scoping) can only read
this shape — a bespoke dialect renders as a raw uuid and the picker as an
unscoped/empty list.

Three real dialects were retired in the 2026-07-08 sweep:

- **decidesk** — per-schema `x-openregister-relations` blocks (46 relations).
  Nothing consumed them; retired to property-level `$ref`.
- **scholiq** — bare-string FKs by naming convention (85 relations). Converted.
- **procest** — proved the **rule-10** carve-out: `case.status` is an FK whose
  valid set is a per-caseType status graph OpenRegister's TransitionEngine
  cannot express, so it is an **editable** `$ref` property with an
  `x-relation-filter`-scoped picker — NOT a `readOnly` field with lifecycle
  transitions (which would freeze it forever behind an always-empty
  `/available-actions`).

## Check

The gate lives inline in the `conduction/hydra-gates` runner (Gate 31); the
validator is the package's `scripts/lib/check_relation_dialect.py`. For each
changed register file:

1. **(a) Banned dialect** — any `x-openregister-relations` key anywhere in the
   file fails. The canonical dialect is the property-level `$ref`.
2. **(b) Relation shape** — a property (or its `items`) with `format:uuid` AND
   a relation-shaped description (`/reference to|verwijzing naar|uuid of the|fk
   to/i`) but no `$ref` fails. The heuristic is deliberately conservative:
   `format:uuid` alone is NOT enough, because Nextcloud-user-id fields (ADR-046:
   `learnerId` = NC user, `learnerRef` = object FK) legitimately lack `$ref`.
   Diff-scoped at the PROPERTY level (ADR-020) — only properties added/modified
   vs `HYDRA_GATE_BASE_REF` are flagged (enforced going forward, like gate 28).
3. **(c) Filter placement** — `x-relation-filter` anywhere except directly on a
   property (inside `items`, inside another `x-*` block, …) fails; on a property
   that is not a relation (no `$ref`, no `x-openregister-relation`) it is inert
   and fails.
4. **(d) Filter tokens** — every `@`-prefixed filter value must be `@objectId`
   or `@object.<existingPropertyOfSameSchema>`. Unknown tokens, nonexistent
   fields, and two-hop `@object.a.b` all fail.
5. **(e) Frozen lifecycle (rule 10)** — a `$ref` + `readOnly:true` property on a
   schema whose `x-openregister-lifecycle` has no `transitions` block and whose
   lifecycle `field` equals that property fails: `readOnly` with no expressible
   transitions is a permanently frozen field.
6. **(f) `$ref` targets** — a string `$ref` must resolve to a schema key in the
   register set (case-exact). A numeric `$ref` is allowed (the live-schema API
   rewrites slugs to ids) but WARNs — registers should author slugs. WARN lines
   are advisory and never fail the gate.

## Reference exemplar

procest `procest_register.json` is the canonical dialect for the converted
relations: `case.caseType` / `case.status` (+ `x-relation-filter`:
`{ "caseType": "@object.caseType" }`) / `task.case`, all `type:string` +
`format:uuid` + `$ref:<slug>`. Note procest still carries unconverted `*Ref`/FK
string properties (rule-7 schema-hygiene debt) — the diff-scoped gate only
surfaces them when a PR touches those lines.

## Fix action

- Banned dialect: delete the `x-openregister-relations` block; move each
  relation onto its property as `format:uuid` + `$ref:<schemaKey>`.
- Relation-shape: add `"$ref": "<targetSchemaKey>"` to the property (verify it
  is a real object FK and not an NC-user-id field, which stays plain).
- Filter placement/tokens: move `x-relation-filter` onto the relation property;
  make every token `@objectId` or `@object.<field>` where `<field>` is a real
  property of the same schema.
- Frozen lifecycle: drop `readOnly` and scope an editable picker with
  `x-relation-filter` (revert to `readOnly` + `transitions` only once OR gains
  FK-based status graphs).
- `$ref`: point at an existing schema key (prefer the slug over a numeric id).

Re-run the gate to confirm zero non-WARN findings, then re-import the register
and confirm references resolve to names in the UI.
