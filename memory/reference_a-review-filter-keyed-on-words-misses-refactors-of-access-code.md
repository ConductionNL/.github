---
name: a-review-filter-keyed-on-words-misses-refactors-of-access-code
description: "A hold-for-review filter that greps diffs for access words (_rbac, hasPermission) lets refactors of access code through unreviewed; key it on the author's own [access] label and on access paths, and fail closed when the PR cannot be read"
metadata:
  node_type: memory
  type: reference
  hub: hub_gates-detection-logic
  originSessionId: f8924ac5-b8db-4ba0-acb8-fa9ba5141373
  modified: 2026-11-08T07:41:09.379Z
  visibility: public
---

2026-11-08 07:40Z, openregister SIG closeout: `cloud-list.sh` held a cloud-lane PR for human-grade review only when its diff matched `_rbac|hasPermission|AuditTrail|...`. Round 8 lanes split RBAC/shares/retention units into small methods (cc <= 5). Those diffs move logic around without naming the flags, so five PRs titled `[access]` (#7015 ObjectGrantResolver share walk, #7017, #7018, #7027, #7029) went straight to the batch; four were in a running batch tree that would have gone to the merge loop on green. Caught by checking why an `[access]` PR sat in candidates; batch killed by PID, nothing merged.

Also fail-open: `gh pr diff ... | grep -q` reads an API error or empty diff as "no access words" → batch.

**How to apply:** a review gate decides on (1) the label the author was REQUIRED to set (`[access]` title), (2) the paths the code lives in (Rbac/Audit/Retention/Share/...), (3) words only as a third signal; and every unreadable input means HOLD. When a new round changes the KIND of change (interface swaps → method extraction), re-check that the gate still sees it. Related: [[a-poll-loop-must-not-read-an-api-error-as-an-answer]], [[the-instrument-answers-about-something-adjacent]].
