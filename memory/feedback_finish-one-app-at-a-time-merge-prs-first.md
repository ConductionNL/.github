---
name: finish-one-app-at-a-time-merge-prs-first
description: "Ruben 19 Nov 2026: finish apps one at a time (thematiq + launchpad, then dossiq, then the rest); per app merge the open PRs first, build second"
metadata:
  type: feedback
  node_type: memory
  hub: hub_programmes
  visibility: public
---

Ruben, 19 Nov 2026 22:10 UTC: "lets completly finish themiq and launchpad and then move on to dossiq and afther that the other apps. Merge pr's first build second".

**Why:** a fleet-wide spread left ~1,700 open PRs and slow per-app progress; finishing one app end to end (PRs, build, live pass) shows real completion.

**How to apply:** per app, run a merge lane first (`~/sig-lanes/merge-lanes/BRIEF.md`: every open PR merged, closed or listed with a reason), then the build phase (`BUILD-BRIEF.md`), then the live pass (`~/sig-lanes/livepass/BRIEF.md`). Start the next app only when the current one has no buildable or runnable task left. Order: thematiq, launchpad, dossiq, then the others (pipelinq, portaliq, shillinq, filinq... per the fleet order).

Related: [[specs-and-boards-fleet-first-then-build]] [[push-to-development-regularly]]
