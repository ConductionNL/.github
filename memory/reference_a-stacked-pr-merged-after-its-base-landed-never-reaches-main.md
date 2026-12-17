---
name: a-stacked-pr-merged-after-its-base-landed-never-reaches-main
description: "12 Nov 2026: design-system #1159 was stacked on feat/boards-a-apps-1 and merged into that branch AFTER #1158 had already taken the branch into main; its 3 boards (DqZaakNotities and two more) never reached main, and both PRs read MERGED"
metadata:
  node_type: memory
  type: reference
  hub: hub_git-safety
  originSessionId: 726ab783-c245-417f-a019-4e0b46e189f6
  modified: 2026-11-12T20:21:05.473Z
  visibility: public
---

On 12 Nov 2026 a design lane opened #1158 (feat/boards-a-apps-1 → main) and #1159 stacked on that branch. I merged #1158 first, then #1159. The second merge landed in feat/boards-a-apps-1, which had already been merged into main, so its commits stayed there. Both PRs showed MERGED, and the remeasure only caught it as one board (DqZaakNotities) "not in the gallery". The fix was a new PR, #1163, from the old branch into main.

**Why:** a stacked PR merges into its base branch, not into main. Once the base PR has landed, GitHub doesn't retarget or flag the child, so "MERGED" means it reached a dead branch.

**How to apply:** merge a stack top-down into the base before the base PR lands, or retarget each child to main (`gh pr edit <n> --base main`) right after its base merges. After landing a stack, check that the child's head commit is in main: `git merge-base --is-ancestor <head> origin/main`. Related: [[hub_git-safety]], [[the-instrument-answers-about-something-adjacent]].

- The inverse trap, 5 Oct 2026: shillinq #1878 was stacked on #1876, which I was holding because its own CI failed the coverage guard. Landing #1878 with a merge commit carried #1876's commits onto development, and GitHub then showed #1876 as MERGED. Before landing the top of a stack, check that every PR below it is landable, or land them bottom-up.
