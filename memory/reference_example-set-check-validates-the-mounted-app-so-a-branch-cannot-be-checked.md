---
name: example-set-check-validates-the-mounted-app-so-a-branch-cannot-be-checked
description: "`example-set:install --check` loads each app's set from the installed (mounted) folder and the live schemas, so it cannot test a branch and cannot see schema fields the instance has not re-imported."
metadata:
  type: reference
  node_type: memory
  hub: hub_patterns-openregister-and-ui
  harvested_from: e7f5038b-4a0d-433d-b9dd-e4a887517d1d.md
  harvest_run: 2026-11-23-0900
  visibility: public
---

- :8080 mounts the SHARED apps-extra checkout, so `--check` checks whatever that checkout holds; there is no option to point it at a clone. Never switch the shared checkout or mount for it. PQ-DATA2's harness `R20/PQ-DATA2/tools/run-check.sh` copies a clone's files into the container's /tmp and runs the loader's real check() as www-data; the DQ-DATA3 copy adds `\OC_App::loadApps()` (without it no app class loads) and a copy of the fragment's `zuiddrecht/` files folder (without it 15 false "not a readable file" refusals).
- The static validator (`tests/example-sets/validate_example_set.py`) gives every lookup a stand-in id, so a lookup that finds nothing passes (three leads looked up pipeline "Sales" that no instance had). Check lookups against the live data by hand.
- After a schema version bump (e.g. pipelinq ticket 1.6.0 with `melding`) :8080's register must be re-imported (occ upgrade with the appstore OFF, then register import) BEFORE the next set load, or one refusal ("ticketType should be one of ...") blocks the whole app's set.
- An `{{object:}}` reference only resolves to something loaded earlier, so file numbers (parts 40 to 71) encode load order.
**How to apply:** before a window, list which mounts are behind development and re-import registers; use the harness for branch checks.

Related: [[openregister-example-set-loader]] [[or-register-import-version-gate-and-force-corruption]]
