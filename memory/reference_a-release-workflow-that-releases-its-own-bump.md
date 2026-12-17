---
name: a-release-workflow-that-releases-its-own-bump
description: "The shared release.yml opened a version-bump PR whose MERGE re-triggered it — 91% of opencatalogi's development history was the workflow reacting to itself; fixed by a job-level if in ConductionNL/.github#532"
metadata:
  node_type: memory
  type: reference
  originSessionId: 51d38a8e-4c1b-41a0-8de0-911b56dfa310
  modified: 2026-08-21T09:07:04.095Z
  hub: hub_release-and-branch-protection
  visibility: public
---

The fleet's shared `release.yml` ends by opening a pull request that brings the
integration branch up to the version it just tagged. **Merging that pull request
is a push to the integration branch**, which triggers the workflow again, which
bumps again, which opens another pull request.

The bump commit carries `[skip ci]`. The **merge commit does not**, so the
marker never gets a chance to work.

Measured on opencatalogi 2026-08-20, last 100 `development` commits:

```
45  chore(release): version bumps
46  merges of release/* branches
 9  actual work          →  91% of history was the loop
```

Cadence ~1 cycle / 10 min, and the base version never advanced — every one of
those releases was `1.0.9-unstable.<timestamp>`.

🔑 **IT DOES NOT LOOK LIKE A LOOP.** Each individual run is a legitimate release
of a real commit. The only symptom is that the branch never settles, which reads
as "someone is committing a lot".

⚠️ **The damage lands somewhere else entirely.** A development branch that moves
every ten minutes **cancels its own in-flight CI by concurrency**. opencatalogi's
dev→beta PR had its E2E and Hydra Gates jobs cancelled repeatedly for exactly
this reason — and a cancelled job renders NO VERDICT, so the promotion could not
be judged at all. See [[the-release-loop-outruns-ci-so-development-is-unverified]].

## The fix (ConductionNL/.github#532, merged 2026-08-21 as 6877af2)

Job-level `if:` on the shared workflow — skip when the triggering push IS the
bump landing, in either merge style:

```yaml
if: >-
  github.event_name != 'push'
  || !(
    startsWith(github.event.head_commit.message, 'chore(release):')
    || contains(github.event.head_commit.message, '/release/v')
  )
```

`workflow_dispatch` is never skipped, so a human can still force a release.

## Verified two-sided, on real merges

| commit | merge | Release |
|---|---|---|
| `e17a614` | `…from ConductionNL/release/v1.0.9-…` | **skipped** ✓ |
| `dca8629` | `…from ConductionNL/chore/drop-orphan-hydra-gitlink` | **success** ✓ |

🔑 **A guard proven only to skip is indistinguishable from one that skips
everything.** The must-RUN half is the half that matters.

⚠️ **`gh run list --commit <sha>` LAGS.** It returned empty for `e17a614` while
the run existed with conclusion `skipped`; querying by workflow a few minutes
later showed it. An empty result there is "not indexed yet", not "never ran" —
do not read it as evidence either way.
