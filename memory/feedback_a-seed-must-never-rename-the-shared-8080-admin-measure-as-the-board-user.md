---
name: a-seed-must-never-rename-the-shared-8080-admin-measure-as-the-board-user
description: "A portaliq pixel-diff seed renamed the shared :8080 admin to 'Pieter Jansen'; lanes must measure as a separate board user (`pieter`) and never change the shared admin account."
metadata:
  type: feedback
  node_type: memory
  hub: dev-environment
  harvested_from: e7f5038b-4a0d-433d-b9dd-e4a887517d1d.md
  harvest_run: 2026-11-23-0900
  visibility: public
---

On 11 Oct 2026 the pipelinq lane created a local board user `pieter` (display name Pieter Jansen) so the pixel tool could log in as the user the boards draw. The portaliq lane's seed script did it differently: it renamed the shared `admin` account on :8080 to "Pieter Jansen". I restored the display name to `admin` and checked it took.
**Why:** every session and lane tests against :8080 as admin; a renamed or reconfigured admin silently changes other sessions' screenshots, assertions and pixel diffs.
**How to apply:** pixel diffs and board measurements run as the separate user `pieter` (`screens-diff.mjs --user pieter`; the password sits in the round6 PIXEL.md brief, not here). Put "never rename, re-role or reconfigure the shared admin account" in every lane brief that seeds data. Board sample data goes in as test data through a repeatable script and never into git.

Related: [[ui-rounds-merge-on-local-green-and-pixel-diff]] [[screens-board-look-round6]] [[concurrent-goal-sessions-share-one-instance]]
