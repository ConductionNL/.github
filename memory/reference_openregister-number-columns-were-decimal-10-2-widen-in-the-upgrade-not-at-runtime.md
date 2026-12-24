---
name: openregister-number-columns-were-decimal-10-2-widen-in-the-upgrade-not-at-runtime
description: "Until openregister #4968 (28 Oct 2026) every OpenRegister number property was stored as DECIMAL(10,2), silently rounding coordinates, rates and weights to 2 decimals; the fix widens columns once in an upgrade step, never at runtime on first use."
metadata:
  type: reference
  node_type: memory
  hub: or-gotchas
  harvested_from: e7f5038b-4a0d-433d-b9dd-e4a887517d1d.md
  harvest_run: 2026-11-23-0900
  visibility: public
---

- Seen twice: Lindelaan case coordinates did not "stick" after an example-data refresh (26 Oct), and a pipelinq product weight of 0.005 kg was stored as 0.01 (27 Oct). The install read-back reported "not kept" because the DB rounded the value.
- #4968: values keep their decimals; a value too precise for the column is REFUSED, never silently rounded.
- The first version widened each existing table the first time it was used. On :8080 and in production that alters hundreds of tables at once right after deploy, so it was changed to a one-time step in openregister's upgrade (repair step), table by table.
- Examples: portaliq `woo-fietspad-locatie` latitude 51.8113 stored as 51.81 (column `numeric(10,2)` from `MagicMapper::mapNumberProperty`); pipelinq weight 0.005 stored as 0.01.
- #4968 parts: `MagicNumberColumn` (scale from `multipleOf`, default DECIMAL(20,6)), repair step `WidenMagicNumberColumns` (never narrows), `tables:reconcile --apply` widens too, and a save refuses a value the real column cannot hold. On an install without the repair step small decimals still round silently (pipelinq used integer `weightGrams`).
**How to apply:** if a numeric example value "does not stick", suspect column precision before the data. Any schema-wide column change in OpenRegister belongs in an upgrade/repair step, not in a code path triggered by a read or save.

Related: [[occ-upgrade-is-the-only-thing-that-runs-a-repair-step]] [[openregister-example-set-loader]]
