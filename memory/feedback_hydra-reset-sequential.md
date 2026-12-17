---
name: hydra-reset-sequential
description: When resetting a Hydra issue to re-run reviews in the no-loop architecture, set ONLY code-review:queued — security-review:queued gets auto-added by handle_completions after code review completes
originSessionId: cc86d019-0937-49f8-9fec-36eab955e279
metadata:
  type: feedback
  node_type: memory
  hub: hub_platform
  visibility: public
---
When resetting a Hydra issue to re-run reviews (e.g. after a manual fix or to re-test), add **only** `code-review:queued`. Do NOT add `security-review:queued` at the same time.

**Why:** The no-loop architecture runs reviews **sequentially** — code first, then security, so the security reviewer sees post-code-fix state (decision 3 in openspec/changes/no-loop-review-pipeline/design.md). The `handle_completions` function auto-queues `security-review:queued` after code review emits a verdict. Setting both labels simultaneously makes the supervisor's review picker dispatch both in parallel, which:
- Defeats the sequential design (security sees pre-fix code)
- Risks git conflicts if both reviewers commit fixes to the same PR branch at once

**How to apply:** Canonical reset recipe for re-reviewing an existing PR under no-loop:

```
REMOVE: needs-input, code-review:{fail,pass,running}, security-review:{fail,pass,running,queued},
        fix:*, fix-iteration:*, build-retry:1, applier:*, build:{queued,running,done}
ADD:    code-review:queued
```

`security-review:queued` will be added automatically once code review completes. Same for `applier:queued` — it follows from the review verdicts, don't pre-set it.

For a brand-new build (no PR yet), add only `build:queued` — every downstream label transitions are driven by `handle_completions`.
