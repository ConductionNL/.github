---
name: judging-a-pr-mid-rebase-causes-rebase-thrash
description: For a while after a dependabot force-push, gh pr checks still answers with the pre-rebase result; treating that as a failure asks for another rebase and the loop never converges.
metadata:
  type: reference
  node_type: memory
  hub: hub_ci-run-state
  visibility: public
---

🔴 **A PR REBASED MINUTES AGO IS NOT A PR THAT FAILED.** Dependabot force-pushes,
GitHub tears down the old check runs and creates new ones, and in the window
between the two `gh pr checks` still answers with the **pre-rebase** result.

An automated sweep that reads that as a failure requests another
`@dependabot rebase`, which resets CI again. The loop never converges and every
pass costs a full CI run per PR. Measured 2026-09-07: five PRs re-rebased on
three consecutive passes while all five were mid-run.

🔑 **Gate on `updatedAt`, not only on the buckets:**

```bash
upd=$(gh pr view "$n" -R "$repo" --json updatedAt -q .updatedAt)
age=$(( $(date +%s) - $(date -d "$upd" +%s) ))
[ "$age" -lt 1800 ] && { echo "settling"; continue; }
```

🔑 **`@dependabot rebase` IS the right tool for a red that is only a stale
base** — most fleet dependabot failures are development's OLD failures, not an
incompatibility. Portaliq/humaniq's `@nextcloud/axios` bumps looked broken for
hours and merged clean the moment they were rebased. Just request it ONCE and
then wait.

🔑 **Wait long, judge once.** A 30-minute settle beats six impatient passes.
