---
name: cloud-routines-act-as-ruben-and-share-his-rest-quota
description: "Cloud routine sessions act on GitHub as rubenvdlinde, so they share the laptop's single 5,000/hr REST quota; idle cloud polling starves local gh too"
metadata:
  type: reference
  node_type: memory
  hub: hub_ci-run-state
  visibility: public
---

Measured 2026-11-12: a PR opened by a cloud routine (stackiq#1726) is authored by `rubenvdlinde`, user id 4021899, the same identity as local `gh`. So every cloud session and every local lane draw on ONE REST budget of 5,000/hr. 39 idle cloud verify lanes polling 19 apps a minute used it up for hours, which made new routine fires 503 (`github_api_unavailable`) and local `gh` calls 403.

GraphQL is a separate 5,000-point budget (blocked inside cloud sessions, available locally). git clone, fetch and push do not count against the REST quota.

Ruleset fact from the same day: openregister main ("ADR-122: main is the integration branch") lets org admins and the Developers team bypass, so Ruben's identity, local or cloud, can merge there. development and beta are read-only under ADR-122 with no bypass at all.

**How to apply:** cloud workers read with git only and use REST just to create and merge PRs; discovery runs locally over GraphQL. A dedicated GitHub App would give the automation its own quota.

Related: [[cloud-lane-rules-must-be-in-the-routine-prompt]]

**Decision 2026-11-12 (Ruben):** limit GitHub calls now (git for reads, REST only to create and merge PRs, GraphQL in batches); a dedicated GitHub App for the automation comes later. He likes the idea, so do not drop it.

**2026-11-12, cloud sessions cannot merge reliably:** inside cloud routine sessions the auto-mode classifier refused bin/merge_tree.sh (the REST merge) intermittently ("Auto-Mode Bypass"), even though Ruben approved cloud merges into development. Workers then stop, so booked lanes drop. Fix: cloud workers verify, fix, review and write tests but never merge; one local lane does every merge. A cloud routine whose whole job is merging into openregister main was refused at creation as well.
