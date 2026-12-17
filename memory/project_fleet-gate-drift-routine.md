---
name: fleet-gate-drift-routine
description: "RESOLVED 2026-08-22 — the Friday fleet routine RUNS; a red drift-sweep means real app drift, not breakage. It is the fleet compliance lever: ship a gate to .github and the sweep names the failing apps."
metadata:
  node_type: memory
  type: project
  originSessionId: 17a86670-4545-47de-87b5-848b0839d1de
  modified: 2026-08-20T20:46:46.957Z
  hub: hub_programmes
  visibility: public
---

# ✅ RESOLVED 2026-08-22 — THE ROUTINE NOW RUNS. Its red is REAL DRIFT, not breakage.

🔴 **Do not repeat the old claim that "the sweep has never run".** `.github#523`
is CLOSED and its premise no longer holds. `FLEET_DISPATCH_TOKEN` is provisioned.

Measured 2026-08-22 (`gh run list --repo ConductionNL/.github --workflow <wf>`):

| workflow | latest | verdict |
|---|---|---|
| `fleet-cve-release.yml` | 2026-08-21 10:32 | **success** |
| `fleet-friday-merge.yml` | 2026-08-21 10:32 | **success** |
| `fleet-drift-sweep.yml` | 2026-08-21 16:06 | **failure — and that is it WORKING** |

The sweep's failure is the sweep doing its job. Its 2026-08-21 run dispatched
`Code Quality` to all 21 apps on `development`, collected a verdict per app, and
exited 1 on:

```
##[error]not green on development: pipelinq shillinq
```

19 apps green, `pipelinq` cancelled, `shillinq` failure. 🔑 **A red fleet-drift
sweep is a finding about the apps, not about the sweep.** Read the VERDICT lines
in the `collect` job before concluding anything is broken — and note the verdict
lines print the OLD app names while linking the NEW repos (`docudesk` →
`.../filinq/actions/...`), per the 2026-08-21 rename.

## Why this is the fleet's compliance lever

A gate change reaches every app **with no commit in that app**: each app's
`Code Quality` calls `ConductionNL/.github/.github/workflows/quality.yml@main`
and resolves the `conduction/hydra-gates` package at run time. So ship a gate to
`ConductionNL/.github` → the sweep tells you which apps fail it. That is the
whole mechanism for "make the fleet compliant and keep it compliant".

⚠️ But gates are **diff-scoped by default** (ADR-020), which makes them blind to
drift already in the tree. For a repo-level invariant, write the gate
**full-tree** — gates 84, 93 and 94 all say so explicitly in their headers.

## Historical (2026-08-20, superseded)

Tracking issue: **ConductionNL/.github#523**.

## Why the design is sound

A gate change reaches every app **with no commit in that app** — each app's
`Code Quality` calls `.github/.github/workflows/quality.yml@main` and resolves
the gate package at run time. The only missing ingredient is *a run*.

🔑 **`schedule:` CANNOT CHOOSE A BRANCH.** Cron runs from the repo's DEFAULT
branch, and the fleet's defaults are split (11 apps `development`, the rest
`main`), so a per-app cron would measure the wrong branch on half the fleet.
The sweep therefore dispatches centrally with `--ref development` explicit.
`workflow_dispatch` does take a ref; `schedule` does not.

## The blocker (needs an org admin — I cannot provision a secret)

1. Fine-grained PAT with **Actions: read and write** on the org (or a GitHub App
   installation token).
2. Org-level secret `FLEET_DISPATCH_TOKEN`, visible to `ConductionNL/.github`.
3. `gh workflow run fleet-drift-sweep.yml --repo ConductionNL/.github --ref main -f ref=development`

⚠️ **Verify it DISPATCHED, not merely that the job went green** — count the
`workflow_dispatch` runs it started in the app repos. A green sweep that
dispatched zero runs is the same non-event as today's failure, just quieter.
See [[a-check-that-did-not-run-looks-exactly-like-one-that-passed]].

⚠️ **Badges filter `event=push`**, so a sweep's findings move no badge — which
is why the sweep carries a `collect` job that reads conclusions directly.
See [[badges-filter-event-push-so-a-sweep-is-invisible]].
