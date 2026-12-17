---
name: the-instrument-reported-success-four-times
description: Four separate instruments reported success or silence over a real failure in one session; the pattern and the fix shape for each.
metadata:
  node_type: memory
  type: reference
  originSessionId: 50a863ee-db9c-4b52-9004-08648059a923
  modified: 2026-08-22T12:31:15.631Z
  hub: hub_ci-run-state
  visibility: public
---

2026-08-21/22. Four in one session, three of them mine to fix.

| instrument | said | actually |
|---|---|---|
| `fleet-shared-dep-bump.yml` | `PR opened` | `gh pr create` was rate-limited; branch pushed, no PR. `${URL:-PR opened}` filled the gap with a lie |
| buildiq `global-setup.ts` | `templates ready … (already present)` | both creates returned **500**. `created.length ? … : 'already present'` — empty in both the nothing-to-do AND everything-failed case |
| shared `quality.yml` E2E job | a Playwright timeout | the cause was a server 5xx whose exception the job **deleted with the container** |
| openregister `ObjectService` | a schema resolved | a pending ref from an unrelated caller, surfacing as *another app's slug* |

🔑 **The shape is always the same: an ambiguous state, and a default that reads
as the innocent branch.** `created` empty means two different things. `URL` empty
means two different things. No log means "nothing happened" or "nobody looked".

🔑 **Cost is displacement, not the wrong word.** Each one resurfaced later as a
symptom in a different layer — a flaky picker, a green sweep with no PRs, a
Playwright timeout — and the hours went into the layer where it *appeared*.
buildiq alone: nc-vue, an openregister register-scope change, a sibling app's
branch, and a stale vendored contract, all investigated, none of them it.

**Fix shape, in order of value:**
1. never let an empty variable render as success — `${X:-optimistic}` is the tell
2. capture the other side's account (server log, response body) when the client
   observation fails
3. say what to read next in the failure line itself

⚠️ `if: failure()` does NOT fire on a **cancelled** job, so a capture step hung
off it produces nothing exactly when a concurrency-cancelled run is the thing
you are trying to explain. Same trap as the tally/trace uploads already
documented in quality.yml.

Related: [[hub_ci-lies]], [[one-tool-green-is-not-the-migration-verified]].
