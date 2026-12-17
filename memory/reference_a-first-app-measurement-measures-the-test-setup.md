---
name: a-first-app-measurement-measures-the-test-setup
description: "learniq's first board measurement (lq1, 2 Nov 2026) scored 0 of 120 mostly because of the test setup: accounts set to English, an undismissed first-run wizard, rows hidden for lacking an organisation and specs pointing at the wrong records; and the measuring tool takes the first visible h1 as the page header."
metadata:
  type: reference
  node_type: memory
  hub: hub_ci-probe-design
  harvested_from: e7f5038b-4a0d-433d-b9dd-e4a887517d1d.md
  harvest_run: 2026-11-23-0900
  visibility: public
---

lq1 causes: five role accounts in English (Dutch click steps fail, text differs); the Nextcloud first-run wizard over 22 rows for three accounts; 10 rows invisible because OpenRegister shows objects without an organisation to admins only (intended, Ruben's January rule; the learniq loader now stamps the instance's default organisation); record rows pointing at primary-school data. LQ-HEADER later found the tool was right about "no page header" on 94 boards: it takes the first visible `h1`, and learniq rendered `h2` titles.
- In lq1 the role accounts lp-teacher, lp-learner, lp-officer, lp-principal and lp-counsellor had lang=en; compdiff's `--skip-first-run <app>` only dismisses the app's own wizard, not Nextcloud's first-run wizard. Check one screenshot per role before running the set.
**How to apply:** before the first measurement of a new app: set the measured accounts to Dutch, dismiss the first-run wizard with the right value (W9E-PREP found the dismiss value was wrong and the wizard came back), dismiss app-own first-run screens and support dialogs, give example rows an organisation, check every spec row points at a live record, and make page titles real `h1`s.

Related: [[a-first-run-overlay-breaks-every-e2e-that-clicks-behind-it]] [[or-rbac-and-multitenancy-intent-2026-01]] [[fix-deploy-then-measure-rounds]] [[a-measuring-stub-can-be-the-bug-you-chase]]
