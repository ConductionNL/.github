---
name: build-work-runs-in-cloud-lanes-not-local
description: "Ruben (12 Dec 2026) wants code and verification work in cloud routines, not local agents, because local clones filled the 503 GB WSL disk; max out one account's routines before moving to the next"
metadata:
  node_type: memory
  type: feedback
  hub: hub_agent-orchestration
  originSessionId: 62e319a7-daf0-4874-a9f5-f2d6ed76fcc0
  modified: 2026-12-12T07:18:43.889Z
  visibility: public
---

Run building, refactoring and dry-run verification as cloud routines (RemoteTrigger), not local sub-agents. Local is for things that need the local machine (the Windows SIG folder, the local Nextcloud).

**Why:** on 12 Dec 2026 ~20 full openregister clones (2 GB each) filled the disk to 116 KB free and a local agent could not even clone; Ruben asked to move everything to cloud lanes. He also has several Claude accounts: "we go account to account, so first max out this account".
**How to apply:**
- One-off cloud jobs: create the routine with `enabled: false` and an hourly-or-slower cron, then `action: run` (routines may not fire more often than hourly; for near-continuous work use several routines at staggered minutes under one lease).
- Trigger creation is rate limited (~10 per minute).
- When local clones are unavoidable, delete each one as soon as its PR is merged, after checking `git status` is clean and nothing is unpushed.

Related: [[a-helper-spawned-by-a-lane-hands-back-to-the-coordinator]].
