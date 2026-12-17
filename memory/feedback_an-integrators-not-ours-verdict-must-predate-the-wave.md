---
name: an-integrators-not-ours-verdict-must-predate-the-wave
description: "When an integrator calls a red gate 'already on development' during a merge wave, check it was red on development before the wave's first merge; gate 104 had gone red through the wave's own merges."
metadata:
  type: feedback
  node_type: memory
  hub: hub_gates-measurement-errors
  harvested_from: e7f5038b-4a0d-433d-b9dd-e4a887517d1d.md
  harvest_run: 2026-11-23-0900
  visibility: public
---

6 Nov 2026, dossiq wave of 31 PRs: the integrator classified every red in the combined run as inherited from development. For gate 104 that did not hold: it went red through merges made earlier in the same wave (likely #5253's reports page), so "red on development" only meant "red on development after we merged half the wave". The same integrator had also not read psalm's output on #5271, which added a PHP install route.
- Related, Oct 2026: lane PRs merged on touched tests only left development red for later lanes (SchemaVersionFloorTest, stale eslint suppressions). A lane names inherited reds per repo with the command that proved them before claiming a red is its own. A known environmental red then: specs whose tsconfig extends the uninstalled @vue/tsconfig fail inside the workspace/server mount and pass in a worktree outside it.
**Why:** during a wave, development moves with every merge, so comparing against the current development head launders the wave's own regressions into "not ours".
**How to apply:**
- Pin the development commit from before the wave's first merge and compare every "inherited" red against that commit, not the moving head.
- Before merging the last PRs, read the raw output of each analyser (psalm, phpstan) for PRs that add PHP routes; do not accept a summary.
- Do not satisfy a gate by making the thing invisible to it (for example turning a card into a plain link); if no honest target exists, put it to Ruben. On 6 Nov he chose: the Archivering card stays as drawn, opens nothing and says the report is not available yet, tracked in dossiq#5279.

Related: [[a-long-red-suite-trains-you-to-dismiss-real-defects]] [[fix-all-issues-encountered]]
