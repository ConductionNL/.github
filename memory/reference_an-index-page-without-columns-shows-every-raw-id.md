---
name: an-index-page-without-columns-shows-every-raw-id
description: "A learniq manifest index page that declares no columns shows every schema property, leaking pupil user ids, tenant ids and uuids; 41 pages did, and the column guard passed them because it read only declared columns"
metadata:
  type: reference
  node_type: memory
  hub: hub_ui-layer-traps
  harvested_from: c16bbb9a-fbd5-4a4c-8e6d-f8e40d55819f.md
  harvest_run: 2026-10-19-0900
  visibility: public
---

learniq, about 2026-10-05. Fix #1735: a unit test fails when an index page on a schema with a pupil user id declares no columns.

Pattern: show pupils through the `learnerName` cell (`src/components/cells/LearnerNameCell.vue`): uses `learnerRef`, falls back to a lookup by `ncUserId`, never blank. Use `fkResolve` only where the ref is reliably filled (Enrolment and final-grade have the field but nothing fills it on write). Adding `learnerRef` changes portal scoping, because the portal scopes on that field.

**How to apply:** a guard that checks only what is declared cannot see the undeclared default; test the default too.
