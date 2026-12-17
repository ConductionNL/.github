---
name: gate-101-pairs-a-register-without-a-schemas-list-with-every-schema-in-its-file
description: "Hydra gate-101 (demo-data-coverage) pairs a register block that has no schemas list with every schema block in the same register.d file, so mixing register-level authorization blocks and schema blocks in one fragment fails 36 schemas that are not even on that register"
metadata:
  type: reference
  node_type: memory
  hub: hub_gates-detection-logic
  harvested_from: 47dfbae6-4ab7-4e69-8834-7d260b08c51c.md
  harvest_run: 2026-10-26-0903
  visibility: public
---

pipelinq #2471, 14 Oct 2026: `register.d/99-zzz-register-access.json` held three register blocks without a `schemas` list next to 16 schema blocks. gate-101 failed with 36 schemas because its checker treated all 16 as belonging to `pipelinq-portal` and `sla`. On development the gate said NOT APPLICABLE, because it only checks registers a diff touches.

- Fix: move the register blocks to their own file (`99-zzz-register-access-registers.json`) that sorts just before the schema file; a script showed the merged register was unchanged (114 values, 0 changed).
- Related quirk: a PR that only bumps a register's version line makes gate-101 check that whole register, so old demo-data gaps (dossiq `dossiqIntegration`, `wooRefusalGround`, `stoppingRule`) surface as reds on an unrelated PR and are inherited.

**How to apply:** keep register-level blocks and schema blocks in separate fragment files.
