---
name: checker-floor-scans-a-local-clone-as-owner-local
description: "checker_floor.py names the component after the checkout's git origin, so a scan of a local or --shared clone reads owner 'local' and fails dockerimage on every head; its scan cache ignores owner/repo, so the wrong scan is reused for that commit."
metadata:
  node_type: memory
  type: reference
  hub: hub_gates-measurement-errors
  originSessionId: f8924ac5-b8db-4ba0-acb8-fa9ba5141373
  modified: 2026-11-13T05:02:54.835Z
  visibility: public
---

The Common Ground checker floor (`checker_floor.py`, ConductionNL/.github branch `feat/checker-floor`) runs the checker's `scan-local.ts`, which takes owner/repo from `git remote get-url origin`. A clone made with `git clone --shared <local path>` has a filesystem path as origin, so the checker resolves owner `local` and repo = the directory basename (`head`). The `dockerimage` criterion only passes when compose/Helm files reference `<owner>/<repo>`, so it reads `fail` on every head, and the score drops with it.

On 2026-11-12/13 fv-merge (`~/memcap-work/sig/fleet/tools/fv-merge.py`) recorded 22 false RED refusals (`checker floor: dockerimage: pass -> fail`) across 9 apps this way.

The scan cache (`~/.cache/hydra-gates/floor-cache/checker`) is keyed on commit + checker sha + scoring digest, NOT owner/repo: a wrong-identity scan is served to everyone who scans that commit afterwards. A re-measure after fixing origin still "failed" because it hit the cache.

**How to apply:**
- Before scanning, `git remote set-url origin https://github.com/ConductionNL/<app>` (fv-merge does this since 13 Nov), or pass `--owner/--repo` to scan-local.
- Purge cache entries whose JSON has `"owner": "local"`. On 13 Nov 14 `local`/`checker-tree` entries from another lane were left in place.
- The control that proved it: measure `development` itself. A criterion that fails on the base is the instrument, not the PR.
- The same uniform signature (one criterion, many unrelated PRs) later showed up as `adrvalidator: warn -> fail` on 7 apps. adrvalidator fetches a remote ruleset (`static.developer.overheid.nl/adr/ruleset.yaml`, which returned 301 on 13 Nov). Unproven, and those rows were left RED.

Related: [[the-instrument-answers-about-something-adjacent]]
