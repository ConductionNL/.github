---
name: my-own-ci-waiter-read-3-of-34-checks-as-green
description: A poll loop using "no check is pending" declared a PR green off 3 registered checks when the pipeline has 34 — right after a push, the other 31 did not exist yet
metadata:
  type: reference
  node_type: memory
  hub: hub_ci-run-state
  visibility: public
---

I wrote a waiter that polled until nothing was pending:

```bash
gh pr checks $PR --json name,bucket \
  | jq -e 'length>0 and (all(.[]; .bucket!="pending"))'
```

It fired within a minute of pushing and printed `=== PR140 ALL GREEN ===`
off **`pass=3`**. The pipeline has **34 checks**. The other 31 had not been
REGISTERED yet, so "none is pending" was trivially true.

`length>0` was my guard against exactly this, and it was useless: 3 > 0.

🔑 **Wait on the RUN, not on the check list, and assert a JOB-COUNT FLOOR:**

```bash
st=$(gh run view $RUN --json status  --jq .status)
n=$( gh run view $RUN --json jobs    --jq '.jobs|length')
[ "$st" = "completed" ] && [ "$n" -ge 25 ]
```

⚠️ Two more traps in the same family, both hit the same night:
- Right after a push there may be SEVERAL runs for one sha (push + pull_request);
  the concurrency group cancels some, and `gh pr checks` reports a
  concurrency-**cancelled** job as `fail`. Correlate `.event` and
  `.conclusion == "cancelled"` before believing a red.
- `gh run list` "completed/success" rows can be Branch Protection / Branch
  Policy / Merge Hygiene — 1 job each — while `Code Quality` is still queued.
  See [[a-green-run-list-can-be-all-non-quality-workflows]].

This is my own instrument reproducing the defect I already have notes about:
**NOT MEASURED WAS SUBTRACTED AS THOUGH IT PASSED.** Counting is the fix, every
time. See [[the-merge-gate-had-four-permissive-defects]].

🔴 **Third and fourth forms, 2026-08-21 — both silent, both mine.**

**A waiter that `continue`s past an API failure without counting it.** The loop
skipped a repo whose `gh api` returned empty, and also skipped incrementing
`pending`, so with every repo failing it printed `=== ALL TERMINAL ===` and
**zero rows**. Absence read as completion.

**A waiter whose jq filter could never match.** In

```
select(.name=="Code Quality" and .head_sha|startswith("580aa6c"))
```

`|` binds TIGHTER than `and`, so this parses as
`select((.name=="…" and .head_sha) | startswith(…))` — nonsense that matches
nothing. The waiter polled 40 times, found nothing, and reported "still not
terminal". Forty minutes spent on a filter that could not hit.

🔑 **A waiter must be able to say "I checked N things".** Print the row count,
or assert it, so a filter that matches nothing cannot masquerade as work in
progress. Both failures are the session's one lesson wearing a new hat: *a
check that did not run looks exactly like one that passed* — and here, a check
that could not run looked exactly like one still running.

✅ **Prefer waiting on an explicit run ID over a filter.** `gh api
repos/O/R/actions/runs/<id> --jq '.status'` has no predicate to get wrong.
Resolve the id ONCE, loudly, then poll it.
