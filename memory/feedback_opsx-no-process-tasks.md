---
name: opsx-no-process-tasks
description: opsx change tasks.md should focus on the work; PR creation, review, merge, and archive are Hydra's coordination concern
originSessionId: dd8520b9-7abd-4b95-9267-39346f76b5f7
metadata:
  type: feedback
  node_type: memory
  hub: hub_quality-coverage-and-tests
  visibility: public
---
opsx change `tasks.md` files MUST NOT enumerate process steps like "open PR against development", "run /opsx:verify", "after merge: archive". Those belong to Hydra's coordination flow, not opsx.

**Why:** PR creation, review cadence, merge, and archive are owned by the Hydra coordinator. When opsx changes also enumerate them, the same step gets tracked in two places — and an opsx change can show as "incomplete" purely because Hydra hasn't run the merge step yet, even though all the actual work is done. Real example: `fix-magic-table-type-coercion` sat at 88% because tasks 9.1-9.3 were "open PR / verify / archive" — pure process, no work — blocking the change from being archivable on opsx criteria alone. The user removed this section on 2026-05-02 and asked to never recreate it.

**How to apply:**
- When writing a new opsx tasks.md (`/opsx:new`, `/opsx:ff`), end the task list with the last real implementation/verification step. Do not add a "PR and archive" or "Rollout" section that lists process steps.
- It is fine to leave a single trailing checklist item like "Code review against spec requirements" if the review is substantive (i.e. someone reads the diff against the spec) — that is verification, not coordination.
- Documentation/release-notes tasks that produce artifacts inside the repo (e.g. "update CHANGELOG", "add migration guide") are work, not process — keep those.
- If an opsx change is at 100% on real tasks but hasn't been archived, that's a Hydra-side gap, not an opsx-side gap. Surface it as a Hydra question.
