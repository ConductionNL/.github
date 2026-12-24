---
name: parallel-bash-calls-cwd-race
description: Parallel Bash tool calls interleave the shared shell cwd — always cd/git -C explicitly in the SAME call; never git stash with parallel agents (stash is shared across worktrees)
metadata:
  node_type: memory
  type: reference
  originSessionId: 2d8c6305-0c5e-4ec2-a856-a1c1a503ee6d
  hub: hub_git-safety
  visibility: public
---

Observed 2026-07-11 during the OpenBuild feature wave: two Bash calls issued in one response share one shell — the second call inherited the first's `cd`, creating a "nextcloud-vue" worktree from the **openbuild** repo (both had a beta branch, so it looked plausible). Inside subagents the same race made two sonnet agents edit each other's worktrees (page-editor files appearing in the data-scopes worktree and vice versa).

**Why:** the Bash tool's cwd persists between calls but parallel calls in one block interleave; subagents inherit the same hazard.

**How to apply:**
- Prefix every shell command with an explicit `cd <dir> && …` or use `git -C <dir>` — inside the same tool call, never relying on prior calls.
- After creating a worktree, verify `git -C <wt> remote get-url origin` before using it.
- NEVER `git stash` when multiple agents/worktrees share a repo — the stash stack is per-repo, shared across all worktrees; a stash/pop cycle in one worktree silently reverted tracked edits in another agent's session. Use fresh clones of the base commit or `git -C … diff` to compare against baseline instead.
- Sub-agent briefs for parallel repo work MUST include these rules explicitly. [[parallel-agent-worktrees]]

- 12 Sep 2026: the coordinator's `cd` into another lane's clone leaked into a subagent's shell, which then reported that clone as its cwd. In the main session use `git -C <dir>` instead of `cd`. Agents pin absolute paths and print `git rev-parse --show-toplevel` inside each run.
