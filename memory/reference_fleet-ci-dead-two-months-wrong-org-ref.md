---
name: fleet-ci-dead-two-months-wrong-org-ref
description: "8 fleet repos call reusable workflows from the nonexistent org `Conduction/.github` — every Code Quality run produced ZERO jobs and failed instantly for two months"
metadata:
  node_type: memory
  type: reference
  originSessionId: ed6daf19-d045-46b0-b960-6a16988be8ce
  modified: 2026-08-01T21:20:51.450Z
  hub: hub_gates-workflow-wiring
  visibility: public
---

2026-08-01, found migrating **larpingapp**, then audited across the fleet.

## The defect

Eight repos' `.github/workflows/*` call reusable workflows from **`Conduction/.github`**.
That org does not exist — the 2026-06-01 rename (commit `e2faa092`, "org rename") went the
**wrong way**. Actions cannot resolve the ref, so **every *Code Quality* run produced ZERO
jobs and failed instantly**.

For two months, on these repos, **nothing ran**: no ESLint, PHPCS, PHPMD, PHPStan, Psalm,
licence scan, security scan or PHPUnit. Correct org is **`ConductionNL/.github`**.

## ⚠️ THREE different causes, one identical symptom (0 jobs)

1. **Wrong org ref** — `Conduction/.github` (404). The bulk of it.
2. **`permissions:` narrower than the callee** → **`startup_failure`**, zero jobs, *even on a
   correct org ref*. This is why opencatalogi's `main` was dead despite pointing at
   `ConductionNL`. Five callers affected.
3. **`action_required`** — benign: a bot-authored PR awaiting manual approval.

🔑 **Count jobs; do not read the `uses:` line.** Reading the ref only finds cause 1:

```sh
id=$(gh run list -R ConductionNL/<app> --workflow code-quality.yml --limit 1 --json databaseId --jq '.[0].databaseId')
gh api "repos/ConductionNL/<app>/actions/runs/$id/jobs" --jq '.total_count'
```

## ⚠️ Fixing it re-arms `sync-to-beta`

`sync-to-beta.yml` was dead for the same two months. Once the ref is fixed it fires on the
next push to `development` and **auto-opens a `development → beta` release PR** carrying
everything accumulated. Seen on **7 repos within minutes**. Those are release decisions —
leave them for a human.

## 🔑 The diagnostic tell

In `gh run list --json name`, a run whose `name` is the **raw path**
(`.github/workflows/code-quality.yml`) **never resolved**. A resolved run shows the
workflow's declared `name:` — `Code Quality`.

```sh
gh run list -R ConductionNL/<app> --limit 6 --json name,conclusion,headBranch
```

## Audit — ⚠️ MUST be done per-branch, not on the default branch

🔑🔥 **My first audit read `contents/...` with no `?ref=`, which returns the DEFAULT branch.**
9 of 17 repos default to `main`, but the fleet *works* on `development`. That audit produced
a reassuring "7 broken / 10 healthy" that was wrong in both directions.

Per-branch (2026-08-01): **`development` is broken on 14 of 16 repos that have one.**

| branch | state |
|---|---|
| `development` **clean** | openconnector, portaliq, scholiq (all touched by the Vue 3 programme) |
| `development` **broken=8–10** | larpingapp, openbuild, pipelinq, procest, opencatalogi, docudesk, softwarecatalog, decidesk, planix, launchpad, shillinq, zaakafhandelapp, doriath |
| `main` also broken | openbuild(2), docudesk(8), launchpad(8), shillinq(8), doriath(8), scholiq(2) |

petstore has no `development` at all. larpingapp's PR #239 proves the fix: 0 jobs → **24 pass
/ 0 fail**.

```sh
gh api "repos/ConductionNL/<app>/contents/.github/workflows?ref=development"   # ← the ?ref= matters
```

`procest` and `softwarecatalog` have workflows but **no reusable calls at all**; `hrmq` has
no workflows directory. Different problem, also worth a look.

## Why it went unnoticed

The run appears in the PR checks list and is **red**, so it looks like an ordinary failing
gate rather than an absent one. Nobody distinguishes "this gate failed" from "this gate never
existed".

⚠️ **I nearly falsified this correctly-diagnosed theory using a stale local checkout** —
openconnector appeared to use the same broken ref yet got 22 jobs. Origin says
`ConductionNL`. Evidence must be `gh api …?ref=` or `git show origin/<branch>:<path>`, never
the working tree. Same trap as [[spec-wording-a-noop-satisfies]].

## ⚠️ The shared workflow is NOT broken — two agents claimed it was

planix's migration agent shipped a **committed code comment** asserting *"the breakage is in
the shared `Conduction/.github@main` reusable workflow, not here"*. False. Its own branch
carried the broken org ref (inherited from `development`, commit `5f4069ac`), and
larpingapp's 24 green jobs against `ConductionNL/.github@main` disprove it directly.

Two wrong theories died on the way to this, both mine, both killed by a positive control:
1. *"undeclared/mistyped inputs"* — petstore/portaliq/scholiq pass the same
   `enable-newman`/`enable-sbom`/`additional-apps` and resolve fine.
2. *"`enable-playwright` broke it"* — planix's agent tried that too, then retracted publicly.

🔑 When a run shows **"This run likely failed because of a workflow file issue"** with 0 jobs,
the fault is in **the caller at the run's `head_sha`** — fetch it with `?ref=<head_sha>`, not
from the default branch, before blaming anything shared.

Same family as [[semrel-green-release-publishes-nothing]] and
[[hydra-gate-runner-set-u-abort-reads-as-green]]: **a gate whose failure and whose absence
look identical.** See also [[quality-tooling]].
