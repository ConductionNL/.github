---
name: no-retry-agent-while-original-may-have-child
description: "Don't launch a retry agent for \"failed\" work before confirming the original spawned no child and the worktree isn't being actively written"
metadata:
  node_type: memory
  type: feedback
  originSessionId: d4c91b29-4ed2-4b91-9e8a-7d8f248c43e1
  hub: hub_agent-orchestration
  visibility: public
---

On 2026-07-03, a workflow subagent tasked to implement OR change #2 appeared to "misfire" — it returned after ~40s / 2 tool calls saying it had "delegated to a background agent" and would wait. I assumed subagents cannot spawn subagents, treated it as a no-op, and launched a fresh retry agent into the SAME git worktree. In fact the original HAD spawned a child agent that was actively implementing. So TWO agents wrote to one worktree concurrently, interleaving edits (the real deliverable + a half-finished duplicate of a prior change's pre-existing fixes). The completed child even flagged "unrelated modifications from a concurrent process sharing this worktree."

**Why:** subagents in this harness CAN spawn children; a short "I delegated, waiting" return is a real in-flight delegation, not a dead no-op. Two agents in one worktree = interleaved/clobbered writes and untrustworthy verification.

**How to apply:** Before relaunching "failed" agent work: (1) check for a running child via the task list / TaskStop, don't assume no-op; (2) never point two agents at the same worktree — one owner per worktree (see [[parallel-agent-worktrees]] / [[parallel-agents-shared-files]]); (3) if pollution already happened, recover by `git checkout -- <specific non-deliverable files>` to revert the intruder's edits (safe, targeted — not `checkout .`), keep the deliverable files, then re-verify from a clean state. Prefer merging the now-updated base branch in to pick up already-merged sibling fixes rather than re-implementing them.
