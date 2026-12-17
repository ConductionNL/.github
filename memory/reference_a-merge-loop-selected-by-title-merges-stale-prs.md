---
name: a-merge-loop-selected-by-title-merges-stale-prs
description: "A merge loop that picks PRs by title prefix (feat(screens)) also merged month-old open PRs out of order (design-system #199, #219, 3 Nov 2026); merge from an explicit number list"
metadata:
  node_type: memory
  type: reference
  hub: hub_git-safety
  originSessionId: 726ab783-c245-417f-a019-4e0b46e189f6
  modified: 2026-11-03T20:42:09.801Z
  visibility: public
---

On 3 Nov 2026 I merged a round's design-system board PRs with a loop over `gh pr list --state open | select(.title|startswith("feat(screens)"))`. The repo also held ~25 open PRs from October (#184–#370) with the same prefix. Two of them were MERGEABLE and merged: #219 (harmless count fix) and #199, which was written to land after #191 and so put an unregistered DqRoutering source on main; reverted with #1042.

**Why:** a title prefix describes a kind of PR, not a round. Old PRs that are still open match it too, and the ones that conflict stay hidden until one happens to be mergeable.

**How to apply:** merge from an explicit list of PR numbers taken from the lanes' hand-backs (or `createdAt` today plus the lane's branch names), and read the list before the loop runs. Run the loop in the background with a log, so a timeout doesn't hide which PRs merged. Related: [[local-verify-then-admin-merge]], [[a-denied-command-may-have-run]].
