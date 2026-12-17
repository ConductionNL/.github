---
name: a-comment-claiming-coverage-elsewhere-stops-anyone-looking
description: "A code comment asserting the gap is covered somewhere else is never checked, and it is what lets a gap survive for months"
metadata:
  node_type: memory
  type: feedback
  originSessionId: ca61e267-179c-409e-98cb-52b170c100e9
  modified: 2026-09-12T13:58:10.444Z
  hub: hub_tests-runs-that-never-ran
  visibility: public
---

Two instances found on 2026-09-12, in unrelated files, with the same effect.

**`case-types-tabs.spec.ts`** opened with: *"Real create + 7-tab edit cycle is
data-dependent and runs in opsx-verify."* It does not. `case-types` CT-15a to
CT-15g are the seven-tab requirements and **not one was cited by any test in
the suite**. The header had stood for about eight months, and the deferral it
pointed at, `TASK-CT-13`, was itself marked `[x] DEFERRED`.

**The map citation in `workflow-operations.spec.ts`** said clustering was
*"asserted in its own suite"*. It was not, and clustering never ran at all: a
`webpackIgnore: true` import 404'd, so the feature was dark and the comment was
the reason nobody checked.

🔑 **The sentence is load-bearing in the wrong direction.** A reader arriving
at a thin test looks for the gap, finds a comment saying it is covered
elsewhere, and stops. The comment is never re-read against the place it names,
because checking it is exactly the work it claims is already done.

**How to apply:**

- When writing one, NAME the file and the test, so it can be checked in one
  `grep`. "Covered by its own suite" or "runs in opsx-verify" cannot be.
- When reading one, check it before believing it. Both of these were false, and
  in both cases the check was under a minute.
- A deferral is worth the same scepticism: `TASK-CT-13` deferred the work AND
  six citations pointed at the deferral, so the deferral read as coverage.

Related: [[hub_tests-that-cannot-fail]], [[a-mutation-that-reddens-the-setup-line-proves-nothing]],
[[a-negation-standing-in-for-an-identity]].
