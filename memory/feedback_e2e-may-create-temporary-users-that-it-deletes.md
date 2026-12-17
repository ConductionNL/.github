---
name: e2e-may-create-temporary-users-that-it-deletes
description: "Ruben allowed e2e specs on the shared :8080 to create temporary Nextcloud users, provided they are named per run, sit only in the app's own groups and are deleted in teardown even on failure"
metadata:
  type: feedback
  node_type: memory
  hub: working-style
  harvested_from: c16bbb9a-fbd5-4a4c-8e6d-f8e40d55819f.md
  harvest_run: 2026-10-19-0900
  visibility: public
---

Ruben, about 2026-10-02 (learniq round 5 live lanes): multi-actor e2e may create temporary Nextcloud users on the shared instance, beyond "touch learniq only".

Rules: names `lq-r5-e2e-<role>-<runid>`; created and deleted through the provisioning API; added only to the app's own groups; deleted in `afterAll` even when the spec fails; a final check that none remain. Archival rows (e.g. learner-profile kept by retention) are reported, not failed. Helper: learniq `tests/e2e/live-fixtures.ts` (`signInAs` closes the first-run modal, sets `cn-support-dialog-shown`, 120 s timeout with `waitUntil: 'commit'`; about 3 min per fresh login on :8080).

**Why:** multi-role flows (teacher, parent, pupil) cannot be proven with admin alone, and the shared instance must not collect residue.
**How to apply:** when the instance goes dark mid-run, the lane lists its leftover fixtures and cleans them up later.
