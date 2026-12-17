---
name: a-new-claude-agent-type-loads-only-in-a-new-session
description: "A custom agent file written to ~/.claude/agents/ is not callable as a subagent_type until a new Claude Code session starts; the memory-scout built 2026-10-16 lives there and costs about 75k Haiku tokens per call"
metadata:
  type: reference
  node_type: memory
  hub: hub_agent-orchestration
  harvested_from: a754bd16-2dbe-4179-9f48-df8be1d4901c.md
  harvest_run: 2026-10-26-0903
  visibility: public
---

On 2026-10-16 the memory tooling was added to Ruben's personal `~/.claude` (his choice: personal, not the shared repo; scout on Haiku):
- `~/.claude/agents/memory-scout.md`: read-only Haiku agent that runs the graph `find`/`hub`/`backlinks` and returns only the relevant memories with their key rule.
- `~/.claude/skills/memory` (`/memory <topic>`, `/memory add`, `/memory check`) and `~/.claude/skills/harvest` (`/harvest`, `/harvest now`, `/harvest status`).
- The rule "read memory before planning, write every durable fact" in `~/.claude/CLAUDE.md`.

Trap: Claude Code loads agent definitions at session start. An agent file written mid-session cannot be used as `subagent_type` in that session; the scout had to be tested by running its instructions in a general agent on Haiku. Skills written mid-session did work at once.

Cost: one scout call still has Haiku read the memory files; the test call took about 39 s and 75k tokens. Cheap for the main context, not free.

**How to apply:** after creating or editing an agent in `~/.claude/agents/`, test it in a fresh session (or emulate it with a general agent and the same prompt); do not conclude the agent is broken because the current session cannot see it.

Related: [[harvest-old-sessions-into-memory-before-they-expire]]
