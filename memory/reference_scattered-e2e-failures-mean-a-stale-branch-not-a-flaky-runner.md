---
name: scattered-e2e-failures-mean-a-stale-branch-not-a-flaky-runner
description: Nine E2E specs failed on my branch and were green on development; three were files I never touched, and I read the spread as a degraded runner. The branch was 17 commits behind and running a test development had deliberately changed.
metadata:
  type: reference
  node_type: memory
  hub: hub_ci-stale-world
  visibility: public
---

dossiq `feat/case-detail-kpis-and-tabs`: 140 passed, 9 specs failed.
`development` at the same time: 147 passed, 0 failed. Three of the nine were
files the branch never touched (`apphost-adoption`, `cases-crud`,
`deelzaak-support`), and inside my own specs one found `.cn-kpi-card` visible
while the next could not find `.cn-detail-page` at all.

I read "failures scattered across untouched specs + internally inconsistent"
as **the environment degrading mid-run**, and planned a same-SHA-twice re-run.

It was **staleness**. The branch was 17 commits behind, including:

```
183880645 test(apphost): the catch-all no longer answers unmatched API paths (#1627)
b408b9090 fix: five live defects that stopped the seeded case flow (#1625)
3f6238e8b fix(e2e): skip the adopted-flow journeys when the flow is not adopted (#1629)
```

Development **changed that first spec** because the behaviour legitimately
changed. My branch still ran the old assertion (`expect(status).toBe(200)`) on a
path that now correctly answers 404. A branch does not run development's tests —
it runs its own copy, frozen at the branch point.

🔑 **Before theorising about the runner, diff your branch against development:**

```bash
MB=$(git merge-base origin/development HEAD)
git rev-list --count $MB..origin/development          # how stale am I?
git log --oneline $MB..origin/development -- tests/   # did a test I run get CHANGED?
```

⚠️ **`git diff origin/development...HEAD` lies about who deleted what.** It
compares against the MERGE-BASE, so a page present in development and absent in
mine reads as "I removed it" when development added it after I branched. Compare
against the merge-base explicitly before concluding you broke something.

⚠️ **The same staleness hides duplicated work.** Development had added
`case-flow-runs` — the same widget I was building as `case-runs` — in #1615
while my branch was open. See [[check-for-a-parallel-fix-before-building-one]];
the check belongs at merge time too, not only before starting.

Related: [[the-same-sha-run-twice-settles-flaky-versus-broken]] is the right tool
for a genuinely flaky run, and the wrong one here — it would have reproduced the
failures exactly and taught me nothing.
