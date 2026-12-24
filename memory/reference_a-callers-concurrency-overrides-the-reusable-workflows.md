---
name: a-callers-concurrency-overrides-the-reusable-workflows
description: "Fixing concurrency on a shared reusable workflow reaches only the callers that declare none — a caller's own concurrency cancels the whole run first, so the shared fix silently applies to a subset"
metadata:
  node_type: memory
  type: reference
  originSessionId: 1dc07e4d-ce7a-43ea-9609-e468fcb93429
  modified: 2026-08-28T09:59:23.937Z
  hub: hub_patterns-ci-gates-and-tooling
  visibility: public
---

**A `concurrency:` block in a CALLER cancels the whole run before the reusable
workflow it calls can apply its own.** So changing `cancel-in-progress` on a
shared `quality.yml` fixes only the repos that declare no concurrency of their
own — and nothing anywhere says which half you got.

Measured 2026-08-28 on the fleet after shipping .github#597, which set
`cancel-in-progress: ${{ github.event_name != 'push' }}` on the shared workflow.
Push runs on `development`, completed runs only:

| caller declares its own `cancel-in-progress: true` | cancelled / completed |
|---|---|
| no  — the shared fix applies | **0 / 11** |
| yes — the shared fix is overridden | **7 / 13 (54%)** |

13 of 21 fleet apps were in the second group. I had already reported #597 as
"fixing the cancellation". It fixed eight.

🔑 **The natural experiment is the right instrument here.** Same shared
workflow, same traffic, same day — the only variable is whether the caller
overrides. That is what turns "my fix should work" into a number.

🔑 **I found it by accident**, noticing push runs still cancelling eleven hours
after the merge — not by checking my own fix had landed. See
[[would-the-instrument-say-the-same-thing-if-it-were-broken]]: the fix WAS
deployed, the config WAS correct, and it still did nothing for most of the
fleet.

🔑 **Grep the callers before claiming a shared-workflow fix is fleet-wide:**

```bash
gh api "repos/<org>/<app>/contents/.github/workflows/<caller>.yml?ref=development" --jq '.content' \
  | base64 -d | python3 -c "import yaml,sys;print((yaml.safe_load(sys.stdin).get('concurrency') or {}).get('cancel-in-progress'))"
```

## Why it mattered here

A cancelled run is **no verdict** and renders as "nothing wrong here" in every
summary that counts failures — see [[a-cancelled-check-is-not-a-failed-check]].
Once runs actually completed, one day surfaced: learniq shipping an eslint
error, dossiq shipping 15 schema-invalid manifest actions that render as empty
clickable rows, launchpad shipping 8 untranslated strings, and openregister
shipping a phpmd violation plus a broken flow-create E2E. None had been
reported by anything.

⚠️ The cost of turning it off is queue depth, not money on a public fleet — but
it IS real: with push runs no longer superseding each other, more runs coexist
per repo. The account ceiling is 60 concurrent jobs.
