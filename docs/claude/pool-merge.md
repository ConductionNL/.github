# Pool merge

The pool merge is the scheduled workflow that lands the fleet's ready pull requests. It is `.github/workflows/pool-merge.yml` in this repository and runs at minutes 13 and 43 of every hour, plus on demand (Actions, Pool merge, Run workflow).

There is no model in the loop. The workflow checks out the pool's state branch (`sig-pipeline/state` in ConductionNL/openregister) and runs its `bin/pool-merge.sh`. That script decides what merges; the workflow does not change it.

## What it merges

A pull request merges when all of these hold:

- It is authored by `rubenvdlinde`, open and not a draft.
- It goes from a `feature/*` or `hotfix/*` branch to `main`, or a `MERGE PLEASE` / `VERIFIED` line in the state branch's `COORDINATOR-QUEUE.md` names it.
- It is not on hold: not listed in `coord/hold.txt`, not `WITHDRAWN` in the queue, not on the openregister never-land list, not in zaakafhandelapp or Softwarecatalogus.
- GitHub reports it mergeable (no conflict).
- Every check finished, and every red check is also red on `main` (`bin/no-new-red.sh`). A cancelled check counts as red.

It merges with a merge commit, past the main rulesets, at most 40 per round (the `max` input changes that for a manual run). Merges into one repository run one at a time. After a round with merges it pushes one `coordinator (pool merge) MERGED ...` line to the queue on the state branch.

The draft flag is the switch: a lane opens a pull request as a draft while it is not ready, and as a normal pull request once it may merge.

## The token

The workflow needs the secret `POOL_MERGE_TOKEN` (repository or organisation secret). Use one of:

- a fine-grained personal access token of an organisation admin, or
- a GitHub App installation token, where the app is a bypass actor on the main rulesets.

Either way it needs contents and pull-requests write on the fleet repositories, and contents write on ConductionNL/openregister for the state branch. Without the secret the job fails at its first step with a clear message and merges nothing.

## Pausing it

Disable the workflow: Actions, Pool merge, "Disable workflow", or

```bash
gh api -X PUT repos/ConductionNL/.github/actions/workflows/pool-merge.yml/disable
```

Enable it again the same way (`/enable`). To keep a single pull request out, make it a draft, or add `<repo>#<n>` to `coord/hold.txt` on the state branch.

## Why a workflow

The same script ran in cloud agent sessions and on a laptop. The sessions' safety check refused admin merges at random, and the laptop is not always on, so the backlog landed in bursts. A scheduled workflow runs the same deterministic script every half hour.
