---
name: a-subagent-cannot-resume-an-old-session
description: "A subagent always starts empty and cannot resume an old Claude session; use `claude --resume <id> -p` for one headless turn, SendMessage only for live sessions, or a fresh agent with a handover brief."
metadata:
  type: reference
  node_type: memory
  hub: hub_agent-orchestration
  harvested_from: 45722d2c-9f6b-45a5-b36d-c1d956fdc2b1.md
  harvest_run: 2026-10-26-0903
  visibility: public
---

Options to continue work from an old session (2026-10-15):
1. `claude --resume <session-id> -p "<instruction>"` from Bash really resumes it with full context, runs ONE turn and prints the answer. Good for short follow-ups or asking what it knew.
2. `SendMessage` only reaches sessions that are live right now (check with ListAgents).
3. A new subagent with a handover brief (state, branches, instance ports, transcript path). Preferred when the old context is huge and mostly unrelated (the example was 22 MB).

Finding the session: the `/resume` picker shows the auto-summary title, not the internal slug (e.g. `modular-dazzling-sloth`), and does not search on the slug. `claude --resume <uuid>` is the reliable route; `/rename <name>` afterwards makes it findable. Transcripts live under `~/.claude/projects/<project-dir>/<uuid>.jsonl`, helper transcripts under `<uuid>/subagents/`.

Related: [[use-more-subagents-to-go-faster]]
