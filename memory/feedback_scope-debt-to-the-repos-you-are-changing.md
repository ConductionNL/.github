---
name: scope-debt-to-the-repos-you-are-changing
description: "all preexisting debt is done" scopes to the repos the task already touches — not fleet-wide; a broad goal line is not a licence to enter every repo
metadata:
  type: feedback
  node_type: memory
  hub: hub_platform
  visibility: public
---

**"ALL PRE-EXISTING DEBT IS DONE" SCOPES TO THE REPOS THE TASK ALREADY TOUCHES.**

2026-08-19. The user asked, sharply: *"BUT YOU ARE WORKING ON HRMIQ WHAT WHERE
YOU DOING IN SCHOLIQ IN THE FIRST PLACE?"*

**Why:** a `/goal` line like "all preexisting debt is done" reads as unbounded,
but the user's mental model is the repo they asked about. Expanding it fleet-wide
turns one feature into a 9-repo sweep they did not ask for and cannot review.

**How to apply:**

- A fleet-wide *feature* justification does NOT extend to fleet-wide *cleanup*.
  Declaring `subject`/`action` in 9 apps was defensible — hermiq's grant matrix
  renders all 177 tools from all 9, so fixing only hermiq's 24 leaves 63 broken
  **in hermiq's own UI**. What was NOT defensible: pipelinq's 133 phpcs errors
  across **74 files**, openregister's 21, and test-stub fixes in procest/scholiq.
  None of that served the feature.
- 🔑 **The test: would this change still be needed if the feature were finished?**
  If no, it belongs to the feature. If yes, it is a separate piece of work that
  needs its own ask.
- ⚠️ **Cost is not only tokens — it is COLLISION.** Two repos (decidesk, scholiq)
  had other agents actively working in them; both had been switched to other
  branches with uncommitted changes. Nothing broke (git aborted the switch; my
  work was already pushed), but I was operating in checkouts other people were
  using. **Check `git branch --show-current` + reflog before assuming a shared
  checkout is yours** — see [[shared-checkout-branch-switched-under-me]].
- When a broad goal line could mean "this repo" or "the fleet", say which reading
  you took **before** acting on the wider one.

Related: [[always-fix-preexisting]] — that rule means fix what you
ENCOUNTER while working, not go looking fleet-wide.
