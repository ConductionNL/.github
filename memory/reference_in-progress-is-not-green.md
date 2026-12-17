---
name: in-progress-is-not-green
description: "I reported \"fleet at zero red\" while 13 of 18 Code Quality runs were still queued or in progress — a status read at the wrong moment, not a verdict."
metadata:
  node_type: memory
  type: reference
  originSessionId: 17a86670-4545-47de-87b5-848b0839d1de
  modified: 2026-08-20T12:40:02.668Z
  hub: hub_ci-run-state
  visibility: public
---

# "IN PROGRESS" IS NOT "GREEN" — I CALLED THE FLEET CLEAN OFF 5 OF 18 VERDICTS

Closing out a session I stated the fleet was **at zero red**. Re-checking the same
claim properly — Code Quality run keyed to each repo's `development` **head SHA**,
selected by workflow **name** — the actual tally was:

```
completed/success   5   (nldesign, launchpad, portaliq, openbuild, doriath)
in_progress         6
queued              6
pending             1
```

Thirteen of eighteen had **not reached a verdict at all**. My "zero red" was read
off earlier completed runs on *older* commits, then carried forward across a batch
of merges that started fresh runs. Nothing was red because nothing had finished.

## Why this is the same defect as the rest of the catalogue

This is [[a-check-that-did-not-run-looks-exactly-like-one-that-passed]] with a
clock on it. A run that has not finished is indistinguishable, in a summary
table, from one that finished clean — unless you print the `status` column
alongside `conclusion`. I printed only the conclusion, and `null` read as "fine".

It is also the twin of [[my-own-ci-waiter-read-3-of-34-checks-as-green]]: there
the sample was too narrow (3 of 34 checks), here it was too *early* (5 of 18
runs). Both are sampling errors that resolve to a false green.

## The rule

**A conclusion is only a verdict when `status == "completed"`.** Assert that
explicitly; never let `conclusion: null` pass through a green summary.

When reporting fleet state, print **both** columns and a terminal-count floor:

```bash
gh api "repos/OWNER/REPO/actions/runs?head_sha=$FULL_SHA&per_page=50" \
  --jq '[.workflow_runs[]|select(.name=="Code Quality")]
        |sort_by(.run_number)|last|"\(.status)/\(.conclusion)"'
```

and refuse to summarise until `pending == 0`.

Two independent traps stack here and both must be closed:
- key the query to the **head SHA** of the branch, or you read a stale run
  ([[gh-cli-reports-absence-as-success]]);
- select by workflow **name**, or a green list can be all non-quality workflows
  ([[a-green-run-list-can-be-all-non-quality-workflows]]).

🔑 **Merging starts new runs. Any fleet-green claim made right after a merge wave
is a claim about the previous commits.**
