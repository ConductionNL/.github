---
name: parity-is-a-failing-test-set-not-a-failing-job-set
description: A failing JOB can hide a NEWLY failing test inside a job that was already red — judge merge parity on the failing TEST set; and a cancelled run reports few failures and masquerades as parity
metadata:
  node_type: memory
  type: reference
  originSessionId: 29f93596-af13-4f74-9c72-47b315316fa2
  modified: 2026-08-21T00:01:53.864Z
  hub: evergreen-refs
  visibility: public
---

# Parity is a failing TEST set, not a failing JOB set (2026-08-21, shillinq)

The merge gate was: *a PR may merge iff its failing set ⊆ the base's known
failing set*. Applied at **job** granularity that is unsafe.

**The catch.** shillinq #993 (retire the hand-rolled object store) reached
`jobs=42 failed=[E2E, Quality Report]` — textbook parity against a base with
the same two red jobs. But inside the E2E job were **three** failing tests, two
of them store-mediated CRUD (*"a BudgetLine persists its 12 monthly amounts on
reload"*, *"deleting a draft removes it"*) — exactly what retiring the object
store could break.

🔑 **A failing JOB can hide a NEWLY failing TEST inside a job that was already
failing.** Extract and diff the failing TEST names.

**How to get a baseline when the base branch has none.** shillinq
`development` had **no completed non-cancelled Code Quality run in the last
60** — every push run is concurrency-cancelled by the next merge (the fleet's
merge cadence), and `chore(release):` PRs do not run Code Quality at all. So
diff against a **sibling PR's** run instead: #967 does not touch the object
store yet failed all three of #993's tests ⇒ all three pre-existing ⇒ #993
genuinely clean. It also exposed a FOURTH failure unique to #967 that
job-parity would have merged blind.

## A cancelled run masquerades as parity

#1013 reported `jobs=38 failed=[Quality Report]` — *fewer* failures than
baseline, which reads like an improvement. It was a **largely cancelled** run:
E2E and 11 other jobs `cancelled`, and the lone "failure" was the aggregator
reacting to that.

🔑 Two guards belong in any poller:
- **count `cancelled` jobs** and refuse to treat the run as a verdict if > 0;
- **compare total job count to a known baseline** (42 here) — a low count means
  something did not run. **NOT MEASURED ≠ PASSED.**

Also: an **unexpanded matrix name** in a job list (`PHPUnit (PHP ${{
matrix.php-version }}, …)`) is the tell that a matrix never expanded.

Related: [[in-progress-is-not-green]],
[[my-own-ci-waiter-read-3-of-34-checks-as-green]],
[[the-merge-gate-had-four-permissive-defects]],
[[parity-not-green-is-the-merge-gate]],
[[a-green-run-list-can-be-all-non-quality-workflows]].
