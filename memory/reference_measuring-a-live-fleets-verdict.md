---
name: measuring-a-live-fleets-verdict
description: "Two ways a fleet-verdict query lies — an unordered run list, and waiting for a quiescence that never comes."
metadata:
  node_type: memory
  type: reference
  originSessionId: 3d7b79db-d70f-4f7d-9e7a-668d3fb3de88
  modified: 2026-08-31T10:11:42.277Z
  hub: hub_ci-run-state
  visibility: public
---

Measuring "is the fleet green?" failed twice on 2026-08-31, both times because the
*query* was wrong, not the fleet.

**1. `gh run list --status completed --limit N` IS NOT ORDERED BY TIME.**
Taking `[0]` read buildiq as `failure` from an 06:58 run while its 07:06 run had
already succeeded. I reported an app red that was green.
🔑 Always `sort_by(.createdAt) | reverse | .[0]`, and filter out `cancelled`
(cancelled is neither pass nor fail — see [instrument-if-broken]).

**2. `pending == 0` NEVER ARRIVES IN A LIVE FLEET.**
A verifier built to wait for quiescence across 21 apps polled for 2.5 hours
reporting "pending=18" and would have run forever: release bots, the 3-hourly
`fleet-back-merge`, and dependency rollouts push continuously. The exit condition
could not be satisfied by a healthy fleet — only by a dead one.
🔑 Ask for **each app's last COMPLETED verdict**, which answers immediately and
is what "is it green" actually means. Never make a live system's silence a
precondition.

**Related:** a PR into `development` has E2E **SKIPPED** by design, so a green PR
proves nothing about E2E — only the post-merge push run does. See [[patterns]]
(E2E-lies) and [[hub_ci-lies]].

Also: `gh api repos/X/contents/<file>` with **no `?ref=`** answers from the
DEFAULT branch. Reading a lockfile that way reported `main`'s version as
`development`'s and nearly justified a downgrade. 🔑 always pass `?ref=`.
