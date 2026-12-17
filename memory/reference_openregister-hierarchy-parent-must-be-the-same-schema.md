---
name: openregister-hierarchy-parent-must-be-the-same-schema
description: "OpenRegister refuses an x-openregister-hierarchy parent property that references a different schema (hierarchy.foreign-reference), and SchemasController answers 500 instead of the 422 the spec promises, so a config import drops the whole schema"
metadata:
  type: reference
  node_type: memory
  hub: or-gotchas
  harvested_from: e9dc2ccf-5bea-4b80-8a5d-ab7a44a62bfc.md
  harvest_run: 2026-10-19-0900
  visibility: public
---

Verified on openregister `development`, 2026-10-07 (dossiq Woo spec reconcile): `HierarchyAnnotationValidator::checkParentProperty()` refuses any `x-openregister-hierarchy` parent that points at another schema, error code `hierarchy.foreign-reference`. It runs from `SchemaMapper::validateHierarchyAnnotation()` (line ~2450), called by `cleanObject()` (~1216). So "child record inherits access from its batch/case of another schema" cannot be expressed as a hierarchy.

`SchemasController::create()` sends that exception through its generic catch: the client gets HTTP 500 "Internal server error", not 422, and on a configuration import the whole schema fails.

**How to apply:** for cross-schema access inheritance use `scope: private` plus per-object grants reconciled from the creating route, not a hierarchy annotation. Read a 500 on schema save as a possible validation refusal.

Related: [[a-union-type-silently-drops-the-whole-schema]]
