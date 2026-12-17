---
name: automerge-on-green-verification
description: "Ruben 16 Dec 2026 - \"yes lets automerge on green verification\": every PR, promotions included, is merged as soon as a non-author lane VERIFIED it green at its current head; not for holds, release PRs, or PRs that need a refused check overridden"
metadata:
  node_type: memory
  type: feedback
  hub: hub_release-and-branch-protection
  originSessionId: 8aebcba9-a0a0-4e07-a1cf-df324429ccd1
  modified: 2026-12-16T07:55:27.169Z
  visibility: public
---

Ruben, 16 Dec 2026 07:30 CET, asked whether promotions (feature/* -> main) should merge as soon as they are VERIFIED, without asking him first: "yes lets automerge on green verification".

**Rule:** the coordinator merges a PR as soon as a merge-a/b/c (or other) lane other than its author has written VERIFIED for it at its current head sha. That includes promotions. Check that the head sha in the VERIFIED line equals the PR's current head; a moved head needs a new VERIFIED.

**Not covered:**
- a PR with an explicit HOLD in COORDINATOR-QUEUE.md (prerequisites, waits);
- release PRs (they follow the release window);
- a PR that needs a refused check overridden (CodeQL, a ruleset): fix the flagged code instead. The classifier refuses such overrides, rightly (filinq#2879, buildiq#2444 on 16 Dec).

**Check holds before every batch merge.** A later VERIFIED line does not lift a standing hold: grep COORDINATOR-QUEUE.md for the PR's latest "hold"/"held" mention and skip it if no line releases it. On 16 Dec my batch merged launchpad#4378 because a second lane VERIFIED it. merge-b had held it for "weakens negative-request assertions", and it did: `expect(asked).toEqual([])` came after a no-op `domcontentloaded` wait. It was fixed forward through env-green-launchpad-frontend.

**After an openregister promotion:** rebuild the conduction demo and rerun the seed and the sweep at once, so a breakage points at that PR.

**Why:** holding openregister#15977 (1124 files) overnight for a yes made every main merge re-conflict it. The pool re-resolved and re-verified it three times.

Recorded as a DECISION line in COORDINATOR-QUEUE.md on sig-pipeline/state. Related: [[finish-and-go-green-on-the-feature-branch-before-the-pr]], [[local-verify-then-admin-merge]].
