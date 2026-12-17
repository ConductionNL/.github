---
name: hydra-gate-schema-property-titles
description: Enforce a human-friendly English `title` AND `description` on every property of every schema in a changed OpenRegister register (`lib/Settings/*register*.json`, `lib/Settings/register.d/*.json`). The nextcloud-vue form/list renderer uses `label:prop.title || key` (`fieldsFromSchema` / `columnsFromSchema`), so a property without a `title` leaks its raw technical key (`governanceBody`, `closedAt`, `eventAttendanceMode`) into the create/edit form and table headers. ADR-011. Diff-scoped at the property level per ADR-020 (only properties added/modified in the PR are flagged) so legacy title debt in a touched register never blocks an unrelated PR. Wired into `scripts/run-hydra-gates.sh` as gate 28. Invoked by the builder before push, by the reviewer as part of the mandatory mechanical block, and by the fixer during retry.
metadata:
  category: Hydra pipeline gate
  tags: [hydra, mechanical-gate, schema, openregister, i18n, adr-011]
---

## Purpose

OpenRegister schemas are rendered into UI directly: the create/edit form
(`CnFormDialog` / `CnAdvancedFormDialog`) and the object tables read the schema
and turn each property into a labelled field/column. The label is computed as
`prop.title || key` (`@conduction/nextcloud-vue` `fieldsFromSchema` and
`columnsFromSchema`). So a property that ships only a `description` and no
`title` shows its raw machine key to end users — the "Create Meeting" dialog
renders `chair`, `closedAt`, `governanceBody`, `eventAttendanceMode` instead of
"Chair", "Closed at", "Body", "Attendance mode".

ADR-011 makes both mandatory: every property MUST carry a human-friendly
English `title` (the field label) and a `description` (the help text). This is
the cheap mechanical pre-deploy check.

## Check

The gate lives inline in the `conduction/hydra-gates` runner (Gate 28); the
validator is the package's `scripts/lib/check_schema_property_meta.py`. Logic:

1. Collect register files under `lib/Settings/` matching `*register*.json` plus
   any `lib/Settings/register.d/*.json` fragment.
2. Diff-scope at the PROPERTY level (ADR-020): when `--scope-to-diff` is set,
   the helper self-scopes to lines changed vs `BASE_REF` (via
   `HYDRA_GATE_BASE_REF` + `git diff -U0`), so only properties ADDED or
   MODIFIED in the PR are flagged. Legacy title debt in a TOUCHED register
   never blocks an unrelated PR — titles are enforced going forward only,
   exactly like the gate-16 spec-coverage helper. (Builder full-repo runs
   leave the env unset and ratchet every property.)
3. For each register, walk `components.schemas.*` (OpenAPI-style register) — or
   a root-level single schema — and for every property assert a non-empty
   string `title` AND a non-empty string `description`. Recurse into nested
   object `properties` and array `items.properties`.
4. Skip meta keys (`@self`, `id`, anything starting with `@`) and pure-`$ref`
   properties (which have no place to carry the metadata).
5. Each offending property prints one finding line; the gate fails with the
   count.

## Reference exemplars

`docudesk` and `softwarecatalog` carry full title+description coverage on their
top-level properties — use them as the quality bar. Titles are concise English
noun phrases ("Governance body", "Start date", "Attendance mode"); descriptions
are one or two sentences of user-facing help.

## Fix action

For each finding, add a `title` (human-friendly English label) and, if absent, a
`description` to the named property in the register JSON. Re-derive the title
from the key only as a starting point — `governanceBody` → "Governance body",
but prefer the domain term a user would recognise ("Body"). Re-run the gate to
confirm zero findings, then re-import the register on the running instance to
verify the form labels.
