---
name: a-conflicted-pr-silently-gets-no-ci
description: "A CONFLICTING PR runs no pull_request workflows at all — the few checks that remain look like a green tick, and reopening or pushing does not fix it."
metadata:
  node_type: memory
  type: reference
  originSessionId: 400eff6d-53e0-4564-a884-e6c802dfeba6
  modified: 2026-08-22T11:21:45.429Z
  hub: hub_ci-run-state
  visibility: public
---

**A PR whose `mergeStateStatus` is `DIRTY` / `mergeable: CONFLICTING` gets NO `pull_request` workflow runs.** GitHub cannot build the merge commit those workflows run against, so it never dispatches them.

**Why it is dangerous rather than merely annoying:** what remains still reports. On integriq#1526 the PR showed **4 checks, all green** — CodeQL and Merge Hygiene — and `gh pr checks | grep fail` said "no failures". I read that as CI-green and told the user so. The real suite is **41 checks**; the `quality` workflow (PHPUnit matrix, phpcs/phpmd/psalm/phpstan, Newman, Playwright, Hydra gates) had not run at all.

**The tell is the COUNT, not the colour.** Compare against a known-good PR on the same repo. 4 vs 41 was visible the whole time.

**What does NOT fix it:** closing and reopening (fires `reopened`, still no merge commit), pushing a new commit (fires `synchronize`, same), or `gh workflow run` (works, but runs `workflow_dispatch` on the branch — it does NOT attach to the PR and is easy to mistake for the PR's own verdict).

**What fixes it:** resolve the conflict. Then the checks appear.

**Diagnose in one call:**
```
gh pr view <N> --repo <owner>/<repo> --json mergeable,mergeStateStatus
```
Do this BEFORE concluding anything from a check list. Also worth ruling out first, cheaply: `gh api repos/<o>/<r>/actions/workflows` (is the workflow `active`?) and `.../actions/permissions` — I wasted time theorising about org rules excluding the workflow when the answer was one API call away.

**CodeQL is not a substitute and does not "double" the quality workflow.** On this fleet it is GitHub's repo/org-level *default setup* (`gh api repos/<o>/<r>/code-scanning/default-setup`), not a workflow file, and its languages are `actions, javascript, javascript-typescript, typescript` — **no PHP**. It passing tells you nothing about PHP correctness.

Same family as [[ci-instruments-that-lie]] and [[hub_ci-lies]]: a check that did not run looks exactly like one that passed.

## A SECOND CAUSE, SAME TELL — the workflow is QUEUED, not absent (2026-08-26)

openregister#2864 read **`7 pass, 0 fail, 0 pending`** and was not conflicting.
It looked finished. The full suite is ~85 checks; `Code Quality` had simply not
started yet — `gh api "repos/<o>/<r>/actions/runs?head_sha=$SHA"` showed it
`status: pending, conclusion: null` while the seven quick workflows had already
completed and reported.

So `mergeStateStatus` clears you of the CONFLICT cause and of nothing else. The
count is still the tell, and the count has at least two causes.

🔑 **Compare the count against a known-good run of the same PR, not against a
feeling.** The same PR had reported 85 checks an hour earlier; 7 was the anomaly
and the number was right there in the history.

🔑 The decisive call is the runs API, not the checks API:
```
gh api "repos/<o>/<r>/actions/runs?head_sha=$SHA" \
  --jq '.workflow_runs[] | "\(.name) | \(.status) | \(.conclusion)"'
```
A workflow that is `queued`/`pending` contributes NOTHING to `gh pr checks` —
not a pending row, not a placeholder. It is invisible there.

## Recurrence 2026-08-28 (dossiq#1434) — and what the silence was HIDING

🔑 **A SQUASH MERGE MAKES THE FOLLOW-UP BRANCH CONFLICT WITH ITSELF.** #1424 was squash-merged, so `development` holds ONE commit containing files the follow-up branch still carries as individual commits: every shared file is an **add/add** conflict. Nothing was wrong with either side — this is a pure artefact of squashing.

🔑 **The tell was the check COUNT, exactly as this file says: 4 instead of 32.** The four that DID run (CodeQL ×3, conflict-markers) are the ones that do not use the `pull_request` merge ref. All four were green.

⚠️ **The last `pull_request` runs described a sha TWO COMMITS BACK** (`5471fbf`, while HEAD was `1ec5ee5`). So the PR page showed green checks that were true — about code that was no longer there. **Read `head_sha` on the run, not the colour on the PR.**

🔴 **What three commits of no-CI concealed, all found within minutes of merging development in:**

| gate | finding |
|---|---|
| phpcs | a constructor arg added with no `@param` — 2 errors |
| coverage ratchet | **213 statements with no test at all** (20.46% vs base 89.13%) |
| coverage ratchet, round 2 | still 2.26% short after the first pass |

The untested 213 were the **seed repair step** — the component whose *absence* the e2e had already caught. So the branch was accumulating exactly the kind of debt its gates existed to stop, while reporting green.

🔑 **Resolution when the conflict is a squash artefact:** merge `development` in and take YOUR side for every conflicted file, but **prove it first** — `git log <squash-sha>..origin/development -- <file>` must show 0 commits for each one. If development touched it after the squash, your side is not strictly newer and `--ours` silently discards their work.

🔑 **`mergeable` is computed ASYNC.** It still said `CONFLICTING` immediately after the fixing push. Re-read it before concluding the fix failed.

## Recurrence 2026-08-31 (humaniq#256) — the conflict WAS the news

Fourth sighting, and the count fell to **1**: only `Conflict markers and PHP
syntax` reported, because it is push-triggered and needs no merge ref. Two
pushes were spent before reading `mergeStateStatus`, which said `CONFLICTING`
the whole time.

🔑 **A conflict on a small, recent PR is evidence about the WORLD, not just about
CI.** The file that conflicted was the very file the PR fixed: another session
had landed its own fix for the same defect (#259, plus a `fieldLabel()` helper)
while this branch was open. Resolving the conflict shrank the PR's net diff
against development from two fixes to one cosmetic line, and it was closed as
superseded.

So when a PR you have just written starts conflicting, ask *who else fixed this*
before resolving → [[check-for-a-parallel-fix-before-building-one]]. Running the
gate against a clean `git archive origin/development` tree answers it in one
call; running it in the merged working tree does NOT, because the merge has
already pulled their fix in and the gate then passes for both trees.
