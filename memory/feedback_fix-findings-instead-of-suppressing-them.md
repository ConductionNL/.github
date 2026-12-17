---
name: fix-findings-instead-of-suppressing-them
description: "Ruben rejects a phpmd/psalm/phpcs finding cleared by adding a suppression; the code must be fixed, and any suppression kept for a real refactor gets a tracked issue"
metadata:
  type: feedback
  node_type: memory
  hub: working-style
  harvested_from: prompts-2026-01.md
  visibility: public
---

During the openregister zero-findings push of 2026-01-05 and 2026-01-06, Ruben caught the
agent clearing findings with `@psalm-suppress` and `@SuppressWarnings` four times:
"you seem to have solved it by suppression, but that doesn't really solve the issue right?",
"we should fix the UnusedPrivateMethod errors from phpmd instead of suppressing them",
"have we only removed the suppressions or also fixed the errors?".

His rule:
- A finding is fixed in code (delete the dead private method, restructure the else, add the type).
- A suppression is acceptable only where a real refactor is needed (class complexity, coupling),
  and each one is written down as follow-up work so it is fixed later. In January this was a
  markdown issue in the repo's issues folder; the current rule is a GitHub issue, see [[always-file-issues]].
- Shrinking the suppression list is its own task: start with the rules that occur least often.
- A fix for one tool must not create findings in another (a phpmd fix that breaks phpcs line length
  or the no-inline-if rule), so re-run all three after each batch.

**Why:** a suppression hides the finding from the count without changing the code, so "0 errors" stops meaning anything.
**How to apply:** report phpmd/psalm numbers together with how many suppressions you added; never close a lint task by suppressing.

Related: [[ask-the-analyser-which-of-its-own-suppressions-are-dead]], [[hub_quality-phpmd]]
