---
name: build-means-implement-not-file-issues
description: "When Ruben says 'build' the issues/work, he means implement the code and fix it — NOT file GitHub/Codeberg tracking issues"
metadata:
  node_type: memory
  type: feedback
  originSessionId: c2504efb-a11f-4ed5-8833-a45e8669836c
  hub: working-style
  visibility: public
---

When Ruben says **"build those issues"** (or "build X"), he means **write the code and fix it**, not open tracking issues. On 2026-07-06 I filed 4 Codeberg issues for deferred [[doriath-credential-leaf]] follow-ups; he corrected: "when i say build i mean build code and fix not file issues."

**Why:** Ruben optimises for shipped working code, not process artifacts. Tracking issues are bookkeeping; the deliverable is the fix in the branch.

**How to apply:** On "build" / "fix" / "do" a list of items, implement each in code (worktree → implement → test → quality/gates → commit → push+merge, the established pattern), referencing the issue with `Closes #N` if one exists so the merge closes it. Only file a standalone tracking issue when the item is explicitly deferred/parked or the user asks for an issue. [[always-file-issues]] still applies for genuinely deferred work, but "build" overrides it — build first.

Correction (keepiq-issues, 2026-10-02..04): `Closes #N` in the PR body does NOT close the issue when the PR merges into `development`; GitHub only fires closing keywords on a merge into the default branch (`main`). After each merge into development, close the issue by hand with a comment naming the PR and sha. See [[closing-keywords-do-not-close-issues-on-a-merge-into-development]].
