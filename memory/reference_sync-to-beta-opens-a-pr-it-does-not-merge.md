---
name: sync-to-beta-opens-a-pr-it-does-not-merge
description: "Sync to Beta creates/updates a PR rather than merging, so beta sits at the scaffold commit and the dev→beta PR's diff-scoped gates measure the WHOLE app — a structural red that is not a regression"
metadata:
  node_type: memory
  type: reference
  originSessionId: 50a863ee-db9c-4b52-9004-08648059a923
  modified: 2026-08-19T19:24:21.078Z
  hub: hub_git-safety
  visibility: public
---

**`Sync to Beta` REPORTS SUCCESS WHILE `beta` NEVER MOVES — BY DESIGN.**

2026-08-19. hermiq's `Hydra Gates` failed on `development` and passed on
`development`, at the **same SHA**, four pairs in a row. Not a flake — perfectly
systematic:

```
run=32277559263  9294df69  event=pull_request  gates=failure
run=32277551414  9294df69  event=push          gates=success
```

The gates are **diff-scoped** (ADR-020), so the two runs scan different file
sets. The `pull_request` twin belongs to **PR #29, `development → beta`** — the
standing release-promotion PR. **All 18 core apps carry one** (openregister
#1711, opencatalogi #538, openconnector #1094, docudesk #71, nldesign #45,
launchpad #22, softwarecatalog #197, larpingapp #90, zaakafhandelapp #247,
procest #18, pipelinq #13, shillinq #63, scholiq #4, portaliq #7, decidesk #2,
openbuild #79, doriath #126, hermiq #29).

🔑 **The shared workflow `ConductionNL/.github/.github/workflows/sync-to-beta.yml@main`
CREATES OR UPDATES A PR. It never merges.** It reports success for correctly
ensuring the PR exists. `beta` therefore advances **only when a human merges** —
which matches the recorded rule that the human gate is dev → beta.

Consequence, and the reason this looks alarming: on hermiq
`git merge-base origin/beta origin/development` is the **initial scaffold commit
of 2026-07-03**. beta has never been promoted, so the PR's diff is the *entire
application* — 724 commits, 451 PHP files. `[gate-16] spec-coverage` fails with
**84 changed method(s) missing @spec** measured against all of history.

⚠️ **That red is structural, not a regression.** Nobody introduced it; the first
promotion of a never-promoted app will always face the whole-app diff. Do not
"fix" it by annotating 84 methods in other agents' in-flight files, and do not
merge the PR — promotion is the user's call.

## The reading that separates the twins

`gh run list --branch development` returns **both** the `push` run and the
`pull_request` run of a dev→beta PR, because the PR's head branch *is*
`development`. Correlate `event` before comparing verdicts, or you will read a
scope difference as non-determinism.

Related: the push twin's green is the **narrow** one — it diffs only the newest
commit. See [[badges-filter-event-push-so-a-sweep-is-invisible]] and
[[an-expression-of-a-pattern-matches-the-pattern]].
