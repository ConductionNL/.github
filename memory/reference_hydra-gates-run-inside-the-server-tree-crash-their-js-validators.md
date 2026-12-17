---
name: hydra-gates-run-inside-the-server-tree-crash-their-js-validators
description: "The hydra-gates checkout at apps-extra/.github sits under server/package.json with type module, so the gates' CommonJS validators crash ('require is not defined in ES module scope') and gate-53 reports a crash, not a verdict; run gates from a clone outside the server tree with HYDRA_GATES_HOME."
metadata:
  type: reference
  node_type: memory
  hub: hub_ci-local-verdicts
  harvested_from: a685307c-2d30-47c9-bc87-ffe41c354e83.md
  visibility: public
---

Found about 2026-10-03 by the learniq gate-debt lane. Node resolves module type from the nearest `package.json` upward; `/home/rubenlinde/nextcloud-docker-dev/workspace/server/package.json` declares `"type": "module"`, so the `.js` validators in the gate package under `server/apps-extra/.github` load as ESM and fail. The working setup: the upstream gate package (the `.github` commit CI pins) cloned outside the server tree, `HYDRA_GATES_HOME` pointing at it, `run-hydra-gates.sh --scope-to-diff` with an explicit base.

.github#815 (2026-10-04) added `scripts/lib/package.json` with `"type": "commonjs"`, and also fixed gate-3 (stubbed out-of-repo interfaces, tab-indented method bodies) and bumped the bundled manifest schema from nextcloud-vue 2.37 to 2.42 (a bot PR vendoring 2.41 would not have fixed `onDemand`). Lanes still reported "gate-53 crashed in its own script" in this workspace afterwards, so treat a gate-53 crash locally as no verdict and use the outside clone.

Related: [[diff-check-gates-skip-without-hydra-gates-home]] [[a-gate-run-from-the-wrong-cwd-or-a-stripped-tree-answers-confidently-and-wrongly]]
