---
name: a-derived-cache-file-on-a-shared-state-branch-can-kill-the-integrator
description: "On 2026-11-09 the SIG integrator stopped with LEASE-LOST although nobody else held the lease: an unpushed local commit to cache/class-times.json conflicted with a newer remote copy on sig-pipeline/state, so every st_sync failed and the lease could not be renewed. Fix: resolve cache/-only conflicts to the remote copy in st_sync."
metadata:
  type: reference
  node_type: memory
  hub: hub_agent-orchestration
  visibility: public
---

On 2026-11-09 at 23:26 UTC the cloud integrator I13 (openregister SIG merge pipeline, state on branch `sig-pipeline/state`) stopped with LEASE-LOST after landing 166 PRs. No other integrator held the lease; the lease file still named I13. Cause: the integrator, the pre-check lanes and the reviewers all write `cache/class-times.json` (derived test timing data). I13 had a local unpushed commit to that file; a newer remote version conflicted, `st_sync` aborted the merge and returned 3, so `lease_renew` failed and the tool reported LEASE-LOST. Its `finish` even printed "LEASE released" while the remote lease stayed. A green 50-PR tree was left unmerged, and main stood still for about 25 minutes before anyone noticed.

Fix (bin/state.sh on the state branch, 2026-11-09): when a merge conflicts only in `cache/` files, take the remote copy and commit; abort only for real state conflicts. Integrator briefs now say: on LEASE-LOST, check whether the state clone only diverged on cache/ files, reset it to origin and re-acquire before stopping.

**How to apply:** any shared state branch with many writers must keep derived data (caches, timings) out of the conflict path: union-merge append-only files, resolve derived files automatically, and never let a derived file decide a lease. When main stops moving, check the integrator's run log first, not the queue.

Related: [[two-agents-in-one-checkout-corrupt-each-others-runs]]
