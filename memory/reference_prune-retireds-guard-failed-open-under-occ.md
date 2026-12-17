---
name: prune-retireds-guard-failed-open-under-occ
description: "openregister:schemas:prune-retired counted zero objects for schemas that held rows, and handled only one row per (app, slug)"
metadata:
  node_type: memory
  type: reference
  originSessionId: 5590796c-35dc-42c0-b6bc-28ed3af4e28f
  modified: 2026-09-05T09:44:43.072Z
  hub: hub_blast-radius
  visibility: public
---

`occ openregister:schemas:prune-retired` is destructive: it drops a schema and
its magic tables. Two defects, both found by RUNNING it on a live instance, both
fixed 2026-09-04 (openregister#3440).

## Its safety guard failed OPEN

Dry run said `0 object(s)`. The apply reported `objects removed=2`.

The guard counted a **different set** from the one the delete destroys, two
independent ways:

1. **RBAC under `occ`.** The count went through `MagicSearchHandler`, which
   applies RBAC and multi-tenancy by default. `occ` has no session, so the CLI
   reads as **Anonymous**, and rows nobody anonymous may see counted as zero.
   (The same trap as [[occ-runs-as-anonymous-so-every-objectservice-call-needs-flags]].)
2. **Linkage.** It iterated only registers that REFERENCE the schema. A schema
   referenced by none counts zero *by construction* — and that is exactly the
   state a half-pruned schema is left in.

Either way an operator read "0 objects, safe to delete" and rows were destroyed.

🔑 The fix: ask the DELETION service what a cascade would remove
(`SchemaDeletionService::countObjectsCascadeWouldDelete()`), over the same table
set the delete enumerates, with `_rbac`/`_multitenancy` off and
`_includeDeleted` ON — a soft-deleted row is still a row the table drop
destroys. And report a mismatch between the guard's count and the delete's.

## It handled ONE row per (application, slug)

`SchemaMapper::findByApplicationAndSlug()` caps at one. The pair is **not
unique in practice** — the import unions schema ids and never removes one, which
is why this command exists. Measured: opencatalogi owned `document` at ids 39
AND 40; the command took 40, printed `Pruned=1, skipped=0`, and left 39
answering every lookup.

🔑 `findAllByApplicationAndSlug()` returns every row, oldest first.

## Using it

It correctly REFUSES while a schema still owns objects, so the real order is:
migrate the rows first (`opencatalogi:cms:migrate-to-portaliq`,
`openregister:organisations:adopt`), then prune. `--force` drops the objects;
`--force-archival` is separate and destroys legally retained records.
