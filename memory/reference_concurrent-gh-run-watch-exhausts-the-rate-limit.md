---
name: concurrent-gh-run-watch-exhausts-the-rate-limit
description: "Several parallel `gh run watch` calls burn the REST rate limit to 0, after which EVERY gh call fails and reads as CI failure."
metadata:
  node_type: memory
  type: reference
  originSessionId: 400eff6d-53e0-4564-a884-e6c802dfeba6
  modified: 2026-08-19T09:22:02.403Z
  hub: hub_ci-run-state
  visibility: public
---

`gh run watch` polls the REST API on a short interval. Running several at once
(one per PR) drains the 5000/hr budget. Once `rate_limit.remaining` hits 0,
**every** `gh` invocation fails — `gh run view`, `gh pr checks`, everything —
and the background-task notifications arrive as `status: failed, exit code 1`.

**That looks exactly like the watched CI runs failing.** On 2026-08-19 four
watchers reported "failed" within seconds of each other while the runs
themselves were healthy and still in progress.

**The tell is the one from [[nextcloud-412-is-csrf-not-a-precondition]]:
EVERY request failing IDENTICALLY is transport, not state.** Four unrelated
runs across two repos do not fail at the same instant.

Diagnose with `gh api rate_limit --jq '.rate | {remaining, reset}'` — it is
cheap and still answers while limited. `reset` is a unix epoch; convert it
before deciding to wait.

**Avoid it:** do not fan out watchers. Watch at most one run, or poll once on
a long interval, and pin the run ID (a stale `gh run list --limit 1` grabs a
previous run anyway — see [[patterns]]). Prefer doing real work during the
wait: the same 30 minutes bought a live flow probe that proved
`apply-mapping` casts and `contract` hashes match the legacy engine.

Related: [[gh-cli-reports-absence-as-success]] — `gh` turns absence
into SUCCESS in some paths and into apparent FAILURE here. Never read a `gh`
non-zero as a verdict about the subject without checking the transport first.
