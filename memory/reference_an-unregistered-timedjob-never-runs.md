---
name: an-unregistered-timedjob-never-runs
description: "A TimedJob class missing from info.xml background-jobs and never added anywhere is dead code; dossiq's appointment reminders were never sent (Sep 2026)"
metadata:
  type: reference
  node_type: memory
  hub: hub_gates-defects-behind-green
  harvested_from: 726ab783-c245-417f-a019-4e0b46e189f6.md
  harvest_run: 2026-11-30-0900
  visibility: public
---

Around 11 Sep 2026, dossiq's `AppointmentReminderJob` and `ShareMaintenanceJob` were found to be TimedJobs neither registered in info.xml `<background-jobs>` nor referenced in `lib/`. No appointment reminder had ever been sent.

Not fixed blindly: switching the job on against a live instance could send a burst of reminders for appointments made while nothing ran, so it may need a cutoff date (went to Ruben as question 27). A test now requires every unregistered TimedJob to state why, and never demands registration. Background jobs are also only registered on app upgrade, so a new job needs a version bump to reach existing installs.

**How to apply:** when auditing an app, list `extends TimedJob` and diff the list against info.xml.

Related: [[a-register-or-seed-change-without-an-app-bump-never-reaches-existing-installs]]
