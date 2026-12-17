---
name: a-pr-check-can-be-skipping-so-the-pr-cannot-prove-the-fix
description: The fleet's E2E job is `skipping` on pull_request and runs only on the development push, so an all-green PR is no evidence at all for an e2e fix.
metadata:
  type: reference
  node_type: memory
  hub: hub_ci-run-state
  visibility: public
---

> ⚠️ **SUPERSEDED 2026-09-08 for the E2E job specifically.** ConductionNL/.github#717
> made `E2E Tests (Playwright)` run on **pull_request** too. Its `if:` now excludes only
> `release/*` and `sync/*` head branches targeting `development`; dependabot branches run
> it deliberately. Verified by reading the condition in `quality.yml`, not on report.
>
> Why it changed: merging faster than CI drains left each push's run queued until the next
> push superseded it — 14 of dossiq's last 20 development push runs were cancelled that way
> with zero jobs, so E2E was becoming unreachable on a busy repo.
>
> **The general lesson below still stands and is the point of this file**: a job that says
> `skipping` did not run, and `pass=40 skipping=7` is not 47 passes. CHECK the condition for
> the job you care about rather than reciting a rule about it — this entry is itself an
> example of a rule that was true, repeated all session, and then quietly stopped being true.

🔴🔥 **AN ALL-GREEN PR PROVES NOTHING ABOUT AN E2E FIX.** In the Conduction
fleet `quality / E2E Tests (Playwright)` reports `skipping` on a `pull_request`
event and runs only on the **development PUSH**. So a PR that changes a
Playwright spec gets 40 green checks and zero of them ran the spec.

Measured 2026-09-07: two e2e "fixes" merged on full-green PRs and both were
wrong on the very next development run.

- openregister #3508: swapped an EXACT text match for
  `.filter({ hasText: 'End' })` over a picker card carrying name + role +
  description + id. `hasText` is a case-insensitive SUBSTRING match, so it chose
  the wrong step of sixty-five, and the next assertion read "the step did not
  reach the canvas". It had; it was the wrong one. Sharper in the sibling spec:
  `Lock an object` is a SUBSTRING of `Unlock an object`, so the filter matched
  both steps the file exists to tell apart. Fixed in #3511 with
  `has: page.locator('.cn-step-picker__name', { hasText: /^End$/ })`.
- filinq #1039: a gate-26 page test pinned `dossierStore.error || <fallback>`'s
  FALLBACK, and an absent id is exactly when the store HAS an error. Assert the
  UNCONDITIONAL element (the heading); assert the conditional one as non-empty
  rather than as one particular string. Fixed in #1046.

🔑 **`gh pr checks <n> --json name,bucket` and look for `skipping` on the job
that would actually exercise your change.** A bucket count of `pass=40
skipping=7` is not 47 things passing.

🔑 **Merging is the only way to test it, and that is fine when the branch is
already red on that spec** — merging cannot make it worse. Say so, then WATCH
the development push run rather than reporting the merge as the fix.

## THE CHAIN: four fixes, each uncovered by the last

openregister's `flow-controls.spec.ts`, 2026-09-07. Every one shipped on an
all-green PR and was found only on the development push:

1. **#3508** — the palette moved to a modal off the toolbar (nc-vue 2.40.0).
2. **#3511** — my replacement used `.filter({ hasText: 'End' })`, a
   case-insensitive SUBSTRING match over a card carrying name + role +
   description + id. Wrong step added; the next assertion said the step "did
   not reach the canvas". It had.
3. **#3517** — THREE buttons on the page are named "Actions". The helper tried
   `.first()` of each selector, opened the wrong menu, and the 45s budget ran
   out before its own descriptive error could fire — so the reported failure
   was the CLEANUP that ran afterwards.
4. **#3519** — the Publish menu item's handler is
   `run: () => { this.publishOpen = true }`. It OPENS `CnFlowPublishDialog`;
   the dialog's primary button publishes. The spec pressed the opener and
   waited on the outcome of a button it never reached, reporting "the POST was
   rejected or swallowed" when the trace showed NO publish request at all.

🔑 **"The request was rejected" and "no request was sent" look identical from
the assertion.** Read the trace's `.network` before believing either. Two of
these four were diagnosed in one step that way.

🔑 **A menu item that sets a flag opens something.** Before asserting an
outcome, check whether the handler performs the action or reveals the control
that performs it.

🔑 **Each fix moving the failure FORWARD is success, not churn** — but say so
plainly, because "still red" reads as no progress.

## ⚠️ SUPERSEDED for E2E specifically, 2026-09-08 14:38Z

**E2E now DOES run on `pull_request`.** ConductionNL/.github#717 (`9362e3b66`) changed
the shared `quality.yml`, so a green PR is now real E2E evidence for an ordinary
feature branch. The job's condition is:

```
enable-playwright && changes.code != 'false' && !cancelled()
  && !(event_name == 'pull_request' && base_ref == 'development'
       && (head_ref startsWith 'release/' || startsWith 'sync/'))
```

So it still skips for `release/*` and `sync/*` branches targeting `development`,
which is what the old deferral was protecting. Dependabot branches deliberately DO
run it.

**Why it changed, and the finding underneath it** (from apps-extra-74, who made it):
merging faster than CI drains means each push's run sits QUEUED and the next push
supersedes it while still pending. Measured on dossiq: **14 of the last 20
development push runs were cancelled while pending**, each with zero jobs and an
`updated_at` equal to the next push's `created_at`. Since E2E ran only on that push,
a busy repo could never produce an E2E verdict at all. Note this is NOT a running
job being killed: `cancel-in-progress` is set only for non-push events, so a push
run in flight is never cancelled. It is a queued run superseded before it starts.

**The generalisable rule survives**: a check that is `skipping` proves nothing, and
"pass=40 skipping=7" is not 47 passes. Only the specific claim "E2E runs ONLY on the
development push" is now false. Verify the condition rather than trusting either
statement: it lives in `quality.yml` and is shared by all 21 apps at `@main`.

**The query that settles whether a COMMIT was tested**, which is more reliable than
reading "the latest run":
`gh api "repos/ConductionNL/<app>/actions/workflows/code-quality.yml/runs?branch=development&event=push&head_sha=<HEAD>"`.
Scoping to the workflow matters: the plain `actions/runs` endpoint returned "no runs"
for all 21 apps. See [[reading-the-newest-run-compares-different-runs-between-polls]].

## 🔴🔥 2026-09-08: THIS IS NO LONGER TRUE FOR dossiq, AND I ACTED ON IT ALL NIGHT

**dossiq's E2E job RUNS on `pull_request` into `development`.** Observed, not
inferred from the workflow:

    PR #1966  quality / E2E Tests (Playwright)   fail       40m56s
    PR #1947  quality / E2E Tests (Playwright)   fail
    PR #1972  quality / E2E Tests (Playwright)   in_progress

The `if:` excludes only `release/` and `sync/` head branches. It was deferred to
promotions in the shared workflow's #618 and **re-enabled** afterwards, because a
`development` push run is usually cancelled before any job starts (14 of the last
20). The comment saying so was in a file I had already read.

🔑 **What this cost.** Believing E2E could not run on a PR, I:

- told four agents and a peer session that a green PR proves nothing about E2E,
  which sent one agent into a whole night of local measurement on a box at load
  56 that produced no usable number;
- **merged #1966 and #1947 while their E2E cell read `fail`**, dismissing it as
  "skips on pull requests anyway". Both merges were defensible on other grounds
  (the failure was the known truncation, red on `development` too) but the
  reasoning I used was false;
- concluded the worker-count change was untestable without merging, and nearly
  held it indefinitely on that basis. It is testable: push it as its own PR.

⚠️ **A stale memory is more dangerous than no memory**, because it is quoted with
confidence and it stops you looking. The entry above was true when written. The
cheap check that beats it, on any repo and in one command:

    gh pr checks <n> --json name,bucket | jq '.[]|select(.name|test("E2E"))'

`skipping` and `fail` are one field apart and mean opposite things.

🔑 **Read the workflow comment you already opened.** The re-enablement was
documented in `code-quality.yml`; I had the file open for other reasons twice
and did not act on it, because I already "knew" the answer.

### ⚠️ AND THE CORRECTION WAS ALREADY IN MEMORY.md WHEN I GOT IT WRONG

The index line I load every session already read:

> ⚠️CHANGED 09-08: E2E now RUNS on a PR into `development` (.github#717); only
> `release/` and `sync/` branches are still deferred.

Another session had found it and recorded it hours earlier. I still told four
agents and a peer session the opposite, because the belief reached me through a
**conversation summary** after a context compaction, and I never re-read the
index entry it contradicted.

🔑 **A compaction summary is a lossy copy of what you believed, not of what is
true.** When it states a fact you will act on repeatedly, check it against the
index and against the repo before spending anything on it. The summary carries
the confidence of the original without carrying its evidence.

- The SUPERSEDED note at the top (.github#717) is itself outdated. On 13 Sep 2026, ConductionNL/.github#768 (Ruben's decision) made E2E promotion-only. The `e2e-promotion-only` input defaults to true and no app overrides it.
- Read the shared `quality.yml` on 1 Oct 2026 (learniq lane 12): `E2E Tests (Playwright)` does not run on a PR into `development` or on a push to `development`. It runs only for beta or main, or on a manual `workflow_dispatch` on a branch with no open PR into development.
- Consequence: no Playwright task can be closed by CI as wired. It needs the live instance or a manual dispatch. Promotion PRs had stayed open for weeks, so promotion-gated E2E almost never ran.
- A skipped matrix job shows its raw `${{ }}` name. Read the `if:` again before relying on any note here.
