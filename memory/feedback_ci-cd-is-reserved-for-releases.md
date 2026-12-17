---
name: ci-cd-is-reserved-for-releases
description: "Ruben 1 Dec 2026: GitHub Actions is reserved for releases; lane and demo work is tested locally or in the cloud lane, pushed with [skip ci], never waits on CI; demo repos' workflows are workflow_dispatch only"
metadata:
  type: feedback
  node_type: memory
  hub: working-style
  visibility: public
---

Ruben, 1 Dec 2026 ~13:00Z: "let's make sure we don't use CI/CD for this work but test everything locally or in the cloud tracks. We need the CI/CD for releases right now."

**Why:** GitHub Actions was saturated (55 to 117 queued runs on launchpad). Release runs kept waiting or getting cancelled, which held up the demos for hours. Every demo-repo push ran a full image build plus the KvK lanes' compdiff steps.
**How to apply:** verification runs locally (Docker on the laptop) or inside the cloud lane. Push with `[skip ci]`, also in squash/merge commit subjects; never trigger, re-run or wait on a workflow. ConductionNL/zuiddrecht and ConductionNL/frankendesk image/CodeQL workflows are `workflow_dispatch` only: a person starts them to publish images. Ruben approved this explicitly in the demo session ("go with 1") after the permission check refused it as "Undermining Oversight" without his direct instruction. Lanes were told via the coordinator sessions. Related: [[zuiddrecht-demo-repo]], [[cloud-lanes-focus-on-themes-launchpad-and-demos]].

Confirmed the same day by both coordinators: FINISH-ORDER.md (sig-pipeline/state) has "NO CI FOR LANE WORK"; merges into development/main stay WITHOUT `[skip ci]` so Release runs. The KvK BUILD-BRIEF has it since 14:00Z, with compdiff run in the lane via PX's LOCAL-MEASURE.md. Queued non-release runs were cancelled: launchpad had 254 queued, thematiq 313. kvk-demo's own workflows are not yet workflow_dispatch; its coordinator asks Ruben first.
