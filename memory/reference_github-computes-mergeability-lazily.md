---
name: github-computes-mergeability-lazily
description: The first mergeable query on a PR kicks off the computation and answers UNKNOWN, so a one-shot read skips most of a batch; poll it.
metadata:
  type: reference
  node_type: memory
  hub: hub_ci-run-state
  visibility: public
---

🔴 **`mergeable` IS `UNKNOWN` ON THE FIRST READ.** GitHub computes mergeability
lazily: the first query starts the job and answers `UNKNOWN`; a second query a
few seconds later returns `MERGEABLE` or `CONFLICTING`.

Measured 2026-09-07 sweeping the fleet's PR backlog: a one-shot
`gh pr view --json mergeable` skipped **76 of 88** PRs as "not mergeable". The
identical script with a 4-try poll merged **53** of the same set.

🔑 Poll it, and treat `UNKNOWN` as "ask again", never as a verdict:

```bash
for try in 1 2 3 4; do
  merg=$(gh pr view "$num" -R "$repo" --json mergeable -q .mergeable)
  [ "$merg" != "UNKNOWN" ] && break
  sleep 3
done
```

🔑 **Check `mergeable` BEFORE the check buckets**, never after: a `CONFLICTING`
PR runs zero workflows and still shows green checks
([[a-conflicting-pr-runs-no-workflows-and-still-shows-green-checks]]).

🔑 **A batch merge conflicts its own siblings.** Merging one lockfile PR
conflicts every other one in the same app. `gh pr comment <n> --body
"@dependabot rebase"` is the answer for dependabot PRs, and it also refreshes a
PR whose FAILURES are just its stale base — worth doing before diagnosing a red
that predates the fix on development.
