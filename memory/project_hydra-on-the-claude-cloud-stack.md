---
name: hydra-on-the-claude-cloud-stack
description: "Plan (13 Dec 2026, parked until after 20 Dec): Hydra's issue-label pipeline moves from OpenRegister flows and local containers to the cloud worker pool; pilot lane and plan are written on sig-pipeline/state"
metadata:
  type: project
  node_type: memory
  hub: hub_programmes
  visibility: public
---

Ruben, 13 Dec 2026: Hydra should run entirely on the Claude cloud stack. PARKED: implement after 20 Dec 2026.

- Analysis (origin/main of ConductionNL/hydra, 6 Dec): the pipeline is driven by issue labels (`build:queued`, stage:state labels per hydra CLAUDE.md), controlled by OpenRegister flows run by hermiq (the shell daemons are gone), with stages builder, gates + Playwright, code review, security review, verdict, human merge or `yolo`. Containers: builder, reviewer, security, applier, nextcloud-test base; isolation by read-only rootfs, egress allowlist, a PAT per persona.
- Ruben's decisions: a cloud session starts its own Nextcloud with a browser for tests; the OpenRegister flow layer is replaced by pool lanes + leases; persona GitHub tokens go in as secrets (`GH_TOKEN` in the cloud environments of three worker accounts, which also spreads GitHub API limits).
- Current coverage, performance and modularity work is NOT moved to Hydra: issue + review + security per small PR would cost 2 to 3 times the worker runs.
- Files: `accounts/HYDRA-ON-CLOUD.md` (plan, start instructions) and `app-lanes/prompts/hydra-pilot.md` (pilot: native Nextcloud + Playwright bootstrap with evidence, one issue through all stages, report + ADR PR in hydra). To start, add the LANES.tsv row given in the plan.

**How to apply:** after 20 Dec, remind Ruben, ask whether the persona tokens are set, then add the pilot row.

Related: [[one-coordinator-account-and-a-worker-pool]] [[hydra-testing]]
**13 Dec:** the cloud environments already install Nextcloud 34 + Playwright Chromium (accounts/ENV-INSTALL.sh on sig-pipeline/state), so the pilot's Part A mostly confirms an existing recipe.
