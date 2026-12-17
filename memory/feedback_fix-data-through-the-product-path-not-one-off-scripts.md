---
name: fix-data-through-the-product-path-not-one-off-scripts
description: "Ruben (Feb 2026): repair or reload data through the app's own import/API path, never with ad hoc PHP scripts or one-time table fixes, because the fix must also work on production"
metadata:
  type: feedback
  node_type: memory
  hub: working-style
  harvested_from: prompts-2026-02.md
  visibility: public
---

Repeated corrections from the Softwarecatalogus work:
- 2026-02-16: "we should re-import using the import API of software catalog, that's also where the correct ordering should happen"; "I want you to reimport through the API and then check the result in the magic table".
- 2026-02-21: "No php scripts, lets reimport the koppelingen.csv instead".
- 2026-02-22: "We need to implement a solution that will also work on prod, so we can't do a one time table fix", which became a batched cron job plus a fallback in the user-creation flow.
- 2026-02-16 and 2026-02-19: a schema change goes into the app's `*_register.json` too, with a bumped schema version, not only into the live database.

**Why:** a hand-run script fixes one database and proves nothing about the code path every other instance uses; the import/API path is what production runs.
**How to apply:** to fix or test data, empty the table and reimport through the product's import endpoint or API, then verify in the magic table. If existing installs need repair, build it as a job or repair step in the app. Note that a register.json change still needs a forced import to land, see [[swc-register-changes-need-forced-import]].

Related: [[or-schemas-and-registers-are-public-lookups-objects-are-scoped]]
