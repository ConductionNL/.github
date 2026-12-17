---
name: the-same-sha-run-twice-settles-flaky-versus-broken
description: "A red E2E on a commit you just merged looks like your regression; the same SHA run twice is the cheap experiment that tells flaky from broken, and it twice cleared a change I was about to revert."
metadata:
  node_type: memory
  type: reference
  originSessionId: 3d7b79db-d70f-4f7d-9e7a-668d3fb3de88
  modified: 2026-08-31T17:05:18.763Z
  hub: hub_ci-run-state
  visibility: public
---

Twice on 2026-08-31 a red E2E landed on a commit that had an obvious culprit,
and **both times the culprit was innocent**:

| app | red on | obvious suspect | same-SHA re-run |
| --- | --- | --- | --- |
| buildiq | `version-rollback` 1 failed/200 passed | the commit changed ONLY `package-lock.json` (`@conduction/nextcloud-vue` 2.27.2) | **201 passed** |
| hermiq | `speech-services` 1 failed/44 passed | the commit was my own npm-overrides change | **45 passed** (push run, same SHA) |

🔑 **The same SHA passing and failing is proof of flakiness, and it is cheap.**
Get it before writing a revert or a fix. I was one step from opening a revert
against nextcloud-vue 2.27.2 — a library that had just gone out fleet-wide.

⚠️ **GitHub attaches SEVERAL check-runs to one SHA, and they can disagree.**
hermiq had `push` → success and `pull_request` → failure on the identical
commit, created 3 seconds apart. Reading "the" check for a SHA gives whichever
the API sorts first. Enumerate them:

```
gh api repos/O/R/commits/$SHA/check-runs --jq '.check_runs[]|"\(.status)/\(.conclusion) \(.name) \(.started_at)"'
```

A superseded or re-run attempt also lingers here: buildiq showed
`completed/failure` beside `in_progress` on one SHA.

🔑 **"Newest completed run" and "the HEAD's checks" answer DIFFERENT questions**
on a fleet this busy, and neither is wrong. Newest-completed is the stable
signal for "is the suite healthy"; HEAD-checks is the honest signal for "is
what is on development right now green". Say which one a number came from —
they disagreed all day, and the flattering one is not automatically the true
one.

**Known flakes left standing** (report them, do not paper over them):
- hermiq `speech-services.spec.ts:387` — ~2 in 8 runs. Waits for
  `[data-testid="cn-ai-input-dictation-error"]` to contain `/private/i`;
  `element(s) not found` after 15s. State-dependent, needs the dictation
  flow's context. A retry or a loosened assertion would be a stand-down.
- buildiq `version-rollback` — FIXED at source in #631: the seed helper
  checked only that no POST errored, never that the chain existed.
  See [[composer-install-hides-a-graph-that-cannot-resolve]] for the same
  "assert the state, not the status code" shape.
