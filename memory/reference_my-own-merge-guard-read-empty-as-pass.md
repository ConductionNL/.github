---
name: my-own-merge-guard-read-empty-as-pass
description: "An auto-merge guard that classified PRs from a GitHub API read merged a known-failing PR when the API returned empty — the session's own lesson, applied to my own tooling"
metadata:
  node_type: memory
  type: reference
  originSessionId: ed6daf19-d045-46b0-b960-6a16988be8ce
  modified: 2026-08-16T01:52:24.147Z
  hub: hub_patterns-research-and-reasoning
  visibility: public
---

Measured 2026-08-16 while landing 15 gate-84 PRs across the fleet.

## 🔴🔥🔥🔥 MY OWN GUARD READ AN EMPTY API RESPONSE AS "NO FAILURES"

The loop merged a PR only if every remaining failure was already red on that
repo's base, and nothing was still running:

```sh
INFO=$(gh api ".../check-runs?per_page=100" 2>/dev/null | python3 -c "...")
RUN=$(echo "$INFO"|cut -d';' -f1); FL=$(echo "$INFO"|cut -d';' -f2)
# empty INFO  =>  RUN="" and FL=""  =>  BLOCK=""  =>  MERGE
```

When the API returned nothing (rate limit / transient), `RUN` and `FL` were both
empty, so the guard concluded "nothing running, nothing failing" and **merged a
PR I had explicitly said I would not merge** because it carried a NEW E2E
failure.

🔑 **The tell was in the loop's own output**: it printed `openconnector#1259
MERGED` a **second time**, for a PR already merged minutes earlier. *A merge that
cannot succeed twice reporting success means the state read came back empty.*
Read your own tool's impossible output as a bug report.

🔑 **Fix: validate the response before trusting it.** The hardened version
refuses when fewer than 5 check-runs come back, and the two remaining merges
were made only after an explicit `checkruns=80` / `checkruns=81` confirmation.

⚠️ This is the same shape as everything else in
[[cancelled-is-not-failed-and-red-bases]] and
[[diagnostics-that-run-only-on-the-failing-arm]] — **absence of
evidence rendered as evidence of absence** — except here the blind instrument
was mine. Any classifier built on a remote read needs an "I could not tell"
branch that is NOT the permissive one.

## 🔑 Chase causality before OR after, but never skip it

The merged PR's E2E failure looked like it could be mine: the job runs
`npm install --save-dev @playwright/test`, a real `npm install`, which the
supply-chain cooldown I had just enabled **does** govern (unlike the
lockfile-driven `npm ci`). That is a genuine mechanism, not a hand-wave.

It was killed by measurement: `@playwright/test`'s `latest` is **1.62.1,
published 16 days earlier**, far outside the 2-day window, so the resolved
version could not have changed. The green base run was also at the **same parent
commit**, so nothing else differed either.

🔑 **Verify the mechanism exists before believing OR dismissing a suspicion** —
and do it *before* merging, not after.

## ⚠️ Check whether another agent is already mid-sweep

Three of the 15 PRs turned out redundant: a second workstream had landed the
identical fix, with a better comment, while mine sat in CI. The **rebase
conflict** was the first sign. Before a fleet-wide sweep, look for someone
else's in-flight branches; closing duplicates afterwards is wasted CI and a
merge conflict for whoever is downstream.
