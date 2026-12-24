---
name: a-poll-loop-must-not-read-an-api-error-as-an-answer
description: "When the GitHub REST limit (5,000/h, shared by every loop and agent on the token) runs out, a loop that parses `gh api` output reads the error JSON as a state and acts on it; guard every parse, and budget the pollers"
metadata:
  node_type: memory
  type: reference
  hub: hub_ci-run-state
  originSessionId: f8924ac5-b8db-4ba0-acb8-fa9ba5141373
  modified: 2026-11-07T23:29:24.494Z
  visibility: public
---

2026-11-07 23:28Z: openregister closeout ran cloud-list (every 5 min: paginated PR list + diff per new PR + `strictcheck.py` fetching file contents), release-loop (1 call per verdict per minute), merge-loop, batch, plus ~10 reviewer agents, all on one token. The REST budget hit 0 (reset 36 min later). release-loop read `{ "message": "API rate limit exceeded" ...` as the PR state, fell into its "closed" branch and marked four approved PRs done, so they would never have been released.

**How to apply:** every loop that does `x=$(gh api ...)` checks the shape before acting (`case "$x" in open\ *|closed\ *) ;; *) skip-and-retry;; esac`), never marks work done on an unparsed answer, and a silent run is not success ([[the-instrument-answers-about-something-adjacent]]). Budget the pollers when many agents share the token: list intervals of 15 min, one fetch per new sha, `git` over https for code (not counted). Check `gh api rate_limit` (free) before blaming the code.
