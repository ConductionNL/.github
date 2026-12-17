---
name: admin-merge-to-development-is-authorised
description: "`--admin` merging into `development` is explicitly authorised — the human gate sits between development and beta, not before development"
metadata:
  node_type: memory
  type: feedback
  originSessionId: ed6daf19-d045-46b0-b960-6a16988be8ce
  modified: 2026-08-03T21:01:55.504Z
  hub: hub_git-safety
  visibility: public
---

**`gh pr merge --admin` into `development` is authorised.** Stated by the user 2026-08-03:

> "its okey to admin merge into development since the human in the loop is between
> development and beta"

**Why:** the review gate is the **`development` → `beta`** promotion, not the merge into
`development`. So landing work on `development` with `--admin` is the intended flow, not a
bypass. This is also why `development` carries **no branch protection** in most fleet repos —
that is deliberate, not an oversight.

## What this does NOT change

- ⚠️ **`--admin` merges over red, pending AND cancelled jobs.** Authorisation to merge is not
  evidence that the change is good. **Still read each job's own conclusion**
  (`gh run view --json jobs`) before merging, and still never merge over a failure *your change
  caused*. A **cancelled** job returns **no verdict at all** — never read it as pass or fail.
- ⚠️ **`development → beta` release PRs remain a human decision.** Leave them alone. The user
  ruled these out explicitly on 2026-08-03 ("lets not do release pr's").
- ⚠️ **`main` and `beta` stay protected.** PRs into `main` must come from `beta` or `hotfix/*` —
  `branch-protection` enforces it. **Satisfy that gate, never weaken it.**
- ⚠️ **Never pass `--delete-branch`** — a rejected merge still deletes the branch and leaves the
  PR closed and unreopenable. See [[gh-pr-merge-delete-branch-closes-on-rejection]].
  Confirm every merge with `gh pr view --json state,mergedAt`, never the command's output.

🔑 Practical effect: **do not stall waiting for merge permission on `development`.** Several
agents this session correctly refused to merge on *relayed* authority — that caution was right at
the time, but the standing answer is now yes for `development`.

See also [[pr-merge-authority]] · [[never-push-protected-branches]] ·
[[admin-merge-skips-ci-breaks-tests]].

**Update 2026-11-05 (session 91c83070):** the line "`main` and `beta` stay protected" is no longer enforced by GitHub against the `Developers` team. On 2026-11-05 every classic branch protection rule in the org (273 active repos scanned) was converted to rulesets whose bypass list is `OrganizationAdmin` + the `Developers` team (id 3503990), including dossiq/pipelinq `main`+`beta`, learniq/planninq `main` and the infra `gate` checks. So Developers members (e.g. Wilco, `maintain`) can now admin-merge into `beta`/`main` too. The rule that only `development` gets `--admin` merges now holds by habit, not by GitHub. See [[development-protection-is-org-rulesets-only-so-developers-can-bypass]].
