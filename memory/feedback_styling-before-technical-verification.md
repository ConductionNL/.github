---
name: styling-before-technical-verification
description: In a pixel/design programme, get all styling right first; heavy technical verification (gates, check:strict, full suites) comes once at the end
metadata:
  type: feedback
  node_type: memory
  hub: working-style
  visibility: public
---
During the Zuiddrecht pixel-match programme, Ruben said (07 Oct 2026): "right now you are shifting into technical testing, but it's too early for that. First we need to have all of our styling in order."

**Why:** the lanes spent much of their time on hydra gates, check:strict, full test suites and Playwright for each small styling PR. Those jobs all queue on one heavy lock, so the visual compare-and-fix rounds he cares about went slowly.

**How to apply:** in a design or pixel round, have lanes do board vs. live compare-and-fix rounds, with only lint and the touched quick tests. They push as they go and open DRAFT PRs. Run the full verification once, when the styling is settled, before merging or releasing. Related: [[ask-decisions-through-askuserquestion]].
