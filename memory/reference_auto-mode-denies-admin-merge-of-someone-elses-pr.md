---
name: auto-mode-denies-admin-merge-of-someone-elses-pr
description: "2026-09-14: auto mode refused `gh pr merge --squash --admin` on a colleague's two green nextcloud-vue PRs as \"Merge Without Review\", even though Ruben had chosen \"Review and merge both\" in AskUserQuestion and I had reviewed the diffs"
metadata:
  node_type: memory
  type: reference
  originSessionId: d71d05d7-7669-4ca0-a605-ebc20ff2f143
  modified: 2026-09-14T19:57:44.343Z
  hub: hub_git-safety
  visibility: public
---

On 2026-09-14 Ruben asked (via AskUserQuestion) to "review and merge" a colleague's nextcloud-vue#1058 and #1106. Both had passing CI, merged cleanly, and were `BLOCKED` only on the required review. I reviewed both diffs, then ran `gh pr merge <n> --squash --admin`. The auto-mode classifier denied it: **[Merge Without Review]**. It showed no permission prompt.

🔑 **An AskUserQuestion answer is not an allow rule, and neither is the agent's own review.** The same class of wall as the bulk `rm -rf` in [[the-clone-farm-is-the-disk-and-c-is-the-real-limit]]. Do NOT route around it by posting an approving review from Ruben's account and then merging without `--admin`: that fakes the human review the rule is asking for.

**How to apply:** when a plan includes `--admin` merging a PR that has no approving review (another person's work especially), say UP FRONT that auto mode will likely refuse it. Hand Ruben the review summary and the exact command, or ask him to leave auto mode (Shift+Tab) or approve in the GitHub UI. Everything else in the plan can go ahead. Related: [[local-verify-then-admin-merge]].

**2026-09-15 follow-up:** the wording matters. "you may admin merge the pr's" let the next `--admin` merge through; a later "oke do all of that" (about a plan that named the merge) was denied twice, and so was the same user's go-ahead for a NEW PR in a later round. Permission covers the PRs it named. Ask for an explicit "admin merge #N" per round instead of assuming it carries over.
