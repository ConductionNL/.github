---
name: a-mounted-apps-background-jobs-can-be-missing-from-oc-jobs-after-a-pull
description: "After the :8080 mounts were pulled dossiq had 0 rows in oc_jobs although info.xml declares 12 jobs; maintenance:repair did not register them, app:disable then app:enable did."
metadata:
  type: reference
  node_type: memory
  hub: dev-environment
  harvested_from: e7f5038b-4a0d-433d-b9dd-e4a887517d1d.md
  harvest_run: 2026-11-23-0900
  visibility: public
---

26-27 Oct 2026 (window REFRESH-6). `oc_jobs` held 0 `OCA\Dossiq\*` rows (OpenRegister had 43), so `PaymentStateProjectionJob` and eleven other jobs never ran and paymentState stayed null.
- `occ maintenance:repair` registered none. `occ app:disable dossiq && occ app:enable dossiq` (exit 0) registered all 12; then run one job with `occ background-job:execute <id> --force-execute`.
- `window.sh data` now counts the app's jobs after repair and does the disable/enable only when the count is 0, then lists the job ids and runs the projection once.
**How to apply:** when a job-driven field is empty on :8080, count the app's `oc_jobs` rows against info.xml first. `background-job:list` showing nothing for the app is the symptom.

Related: [[a-job-class-rename-orphans-its-oc-jobs-row]]
