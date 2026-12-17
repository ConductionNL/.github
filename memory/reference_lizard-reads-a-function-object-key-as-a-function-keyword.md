---
name: lizard-reads-a-function-object-key-as-a-function-keyword
description: "lizard's JavaScript reader treats an object key named `function:` as a function keyword and its frame stack runs empty, raising IndexError on the whole file, so gate 122 cannot measure it."
metadata:
  type: reference
  node_type: memory
  hub: hub_gates-measurement-errors
  harvested_from: e7f5038b-4a0d-433d-b9dd-e4a887517d1d.md
  harvest_run: 2026-11-23-0900
  visibility: public
---

Found 3 Nov 2026 in dossiq SearchPlanDialog.vue (PR #5162). lizard 1.24.3 (gates' copy and the pylib copy) raised IndexError; there was no get()/set() shorthand and the apostrophes were harmless, bisecting showed the trigger was `{ name, function: ... }` custodian rows.
Fix: build the key as a computed key in one helper, e.g. `custodianRow(name, role)` writing `[`function`]`-style key; the `{ name, function }` shape is unchanged for callers. After the change lizard printed 23 units.
**Why:** the gate reported "1 file NOT measured" and a hidden IndexError, which reads like a gate wiring problem.
**How to apply:** when gate 122 / lizard dies with IndexError on one JS/Vue file, grep it for an object key `function:` before suspecting the gate install.

Related: [[lizard-js-ts-parser-merges-functions]]
