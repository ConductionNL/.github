---
name: actions-stalls-org-wide-with-everything-reporting-green
description: "GitHub Actions stalls org-wide with 0 runs in progress while githubstatus.com reports Actions operational, repos are public, and no incident is open — the only tell is that NOTHING has completed for N minutes"
metadata:
  node_type: memory
  type: reference
  hub: hub_ci-run-state
  visibility: public
---

2026-08-30, twice in one day (≈08:00 and ≈20:26 UTC). The fleet's CI stops
entirely:

    in_progress across 10 repos   0
    queued                        450+
    oldest queued run             52 minutes
    githubstatus.com Actions      operational
    unresolved incidents          0
    repo visibility               PUBLIC  (so minutes are free)

**Every instrument says healthy.** Status page green, no incident, free
minutes, and the runs are not failing — they are simply never picked up.

🔑 **The only reliable tell is a COMPLETION timestamp, not a status.** Ask
when anything last finished:

    gh run list --repo <r> --status completed --limit 1 --jq '.[0].updatedAt'

If that is 40 minutes ago across several repos while hundreds sit queued, it
is a stall. `queued` on its own proves nothing — a deep queue looks identical
to a dead one until you check whether the far end is still producing.

⚠️ **Do not read it as the 60-concurrent-job ceiling.** At the ceiling you see
60 in progress; here you see ZERO. Different failure, opposite evidence.

**It resolves on its own.** The first one cleared after roughly an hour with
no intervention. Cancelling the queue does not help and costs every run a
re-dispatch.

**What it does to a session.** Everything gated on green stops: promotion
sweeps, merge-when-green watchers, and any "verify before continuing" rule.
Watchers keep polling and report `pending=N` forever, which reads like slow
progress rather than a stopped world. Check the completion clock before
concluding a watcher is merely patient.

Related: [[a-merge-sweep-can-outrun-its-own-ci]] and
[[zero-pending-is-not-a-complete-check-set]] — other ways the CI picture
misleads.
