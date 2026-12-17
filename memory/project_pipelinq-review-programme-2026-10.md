---
name: pipelinq-review-programme-2026-10
description: "Programme from Ruben's 2026-10-06 pipelinq beta review: 37 points plus H1-H3, seven fix rounds through development, beta and cloud.conduction.nl; ledger ~/memcap-work/pipelinq-review/STATE.md, local test instance pqrev-nc on :8099"
metadata:
  type: project
  node_type: memory
  hub: hub_programmes
  harvested_from: a2e60d1a-3f96-4267-9c36-db609fd6c69e.md
  harvest_run: 2026-10-26-0903
  visibility: public
---

Goal (2026-10-06): build every point of Ruben's pipelinq beta review with OpenSpec, test, merge to development, then beta, then deploy on cloud.conduction.nl. Additions: H1 view switch (`config.views` on dashboard/detail pages, nc-vue #1344), H2 dossiq change-case-type modal with dropped/ported/required preview (dossiq #3325), H3 OpenRegister flow detail and run detail pages (#4439).

- **Ledger:** `~/memcap-work/pipelinq-review/STATE.md` (items A1-G2, H1-H3, every PR and decision; resume point at the bottom). Briefs under `audit/`, fleet rollout ledger `fleet/STATE.md`.
- **Test instance:** compose project `pqrev` (container `pqrev-nc`) on http://localhost:8099, app store off, mounting the clones `~/memcap-work/pipelinq-review/pipelinq` and `instance/apps/dossiq`; OpenRegister at `instance/apps/openregister`. After a WSL restart the containers stop; start them and expect an `occ upgrade`.
- **Repos touched:** pipelinq, dossiq, openregister, nextcloud-vue (2.62 to 2.80), learniq, portaliq, hermiq, 16 fleet apps (wizard rollout), ConductionNL/.github (#832 manifest in packages, schema syncs).
- **State 2026-10-16:** rounds 1-7 merged and on beta; cloud runs OpenRegister 2.1.40-beta, pipelinq 0.5.20-beta (round 7 verified live), dossiq 0.4.52-beta. dossiq 0.4.53-beta install on 2026-10-15 left cloud in maintenance; needs `occ upgrade` in the AIO container by Ruben, then install and live-check round 7. hermiq #1150 waits for Ruben's key in :8099 Admin > AI for the end-to-end test, then store and cloud.
- **Open follow-ups for Ruben:** commit hook that formats staged files in dossiq; 17 test exclusions citing non-existent tests in dossiq; screen-reader text for yes/no check cells; CodeQL alert in an nc-vue test file.

Related: [[setup-wizard-and-form-rules-from-the-pipelinq-review]] [[updating-apps-on-cloud-conduction-nl]] [[hermiq-uses-nextcloud-ai-settings-not-its-own-key]] [[admin-merge-when-every-red-is-inherited]]
