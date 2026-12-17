---
name: parallel-prs-bumping-one-hardcoded-count-merge-clean-and-fail-together
description: "Two parallel PRs that each add a registry entry and bump the same hardcoded assertCount make the identical one-line change, so git merges them cleanly and the combined tree fails one short"
metadata:
  node_type: memory
  type: reference
  hub: hub_git-safety
  originSessionId: f8924ac5-b8db-4ba0-acb8-fa9ba5141373
  modified: 2026-11-08T12:19:51.423Z
  visibility: public
---

2026-11-08, openregister round 9, batch tree 989e1d3b4b (30 PRs): `NotificationsRegistrarTest` and `SearchRegistrarTest` failed with "actual size 25 matches expected size 24". Each PR added one binding and bumped `assertCount(23)` to 24. Identical edits on one line merge without a conflict, so the tree held two new bindings and a count that allowed for one. Each PR was green alone.

A merge-tree check cannot see this; only the suite on the merged tree does. In this round the count sat in three registrar tests (Files, Notifications, Search), and about 4 of the 171 open PRs touched those registrars.

**How to apply:** in a parallel round, expect this on any exact count over a registry. Assert a floor (`assertGreaterThanOrEqual`) or derive the count from the data, since the `assertSame` on the full list already catches a wrong binding. Land that change when no open PR is bumping the line: mid-round it conflicts with exactly those PRs, so let the batch park them and change the test afterwards.

Related: [[two-prs-that-merge-cleanly-can-still-break-together]], [[landing-squash-prs-in-series-needs-the-test-suite-between-merges]], [[land-many-prs-with-a-merge-train]], [[a-clean-auto-merge-can-still-collide-on-a-register-version]]
