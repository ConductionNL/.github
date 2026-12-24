---
name: finish-apps-one-at-a-time-for-score-and-specs
description: "Ruben 13 Nov 2026: finish the fleet app by app in a fixed order, for both the quality score and the spec builds; never spread the work across all apps at once"
metadata:
  node_type: memory
  type: feedback
  hub: working-style
  originSessionId: f8924ac5-b8db-4ba0-acb8-fa9ba5141373
  modified: 2026-11-13T21:00:04.052Z
  visibility: public
---

Ruben, 13 Nov 2026 (while travelling): "we should focus on finishing app for app in order, that goes for both the quality rating and the building of the specs."

Order: dossiq, pipelinq, openregister, portaliq, shillinq, filinq, then learniq, decidiq, hermiq, humaniq, integriq, planninq, buildiq, keepiq, launchpad, opencatalogi, stackiq, versioniq, larpinq, thematiq.

**Why:** the cloud claim order was by task type first, so cover and fix tasks for all 20 apps came before any build, and local lanes worked on later apps in parallel. Nothing ever got finished.

**How to apply:** the cloud workers claim in this order. First come verify, review and merge tasks for PRs that are already open. Then all other work goes by the app's position in `queue/app-order.txt` on the `sig-pipeline/state` branch, and by type rank within an app (`bin/work.sh` `_task_rows`). Local lanes go to the frontmost unfinished app's gaps, not to later apps. To change the order, edit `app-order.txt`, not the created timestamps.

Related: [[build-first-live-check-per-app-later]] [[specs-and-boards-fleet-first-then-build]]
