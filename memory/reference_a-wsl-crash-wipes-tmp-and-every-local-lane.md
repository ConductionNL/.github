---
name: a-wsl-crash-wipes-tmp-and-every-local-lane
description: "A WSL crash kills every local sub-agent and wipes /tmp, including the session scratchpad where lane briefs lived; recover the exact prompts from the session transcript jsonl and relaunch with a resume preamble"
metadata:
  type: reference
  node_type: memory
  hub: dev-environment
  visibility: public
---

On 2026-11-11 at about 22:19 UTC, WSL crashed in the middle of the overnight run.
- All 20 local lanes died. ListAgents showed no subagents at all.
- /tmp was wiped, and with it the session scratchpad (`/tmp/claude-1000/.../scratchpad`), where some lane briefs had been written.
- Background shells were marked "stopped" with no completion record.
- Cloud lanes (RemoteTrigger routines) were unaffected.

**How to recover:**
1. Every Agent tool_use input is still in `~/.claude/projects/<proj>/<session>.jsonl`. A small Python pass over the file collects `tool_use` blocks with `name == "Agent"` and writes each `input.prompt` to a file under a non-tmp directory (used: `~/memcap-work/sig/recover/`).
2. Relaunch each lane with: "read RESUME-PREAMBLE.txt, then your brief file". The preamble covers:
   - salvage the lane dir, adding untracked files explicitly;
   - re-take your own leases;
   - restart only the background processes you still need;
   - remove only your own docker stacks;
   - the new end time, and that the lane decides everything itself.
3. Rerun the background shells only for the items that had not finished. Check the outputs, for example whether gates.json exists for each app.

**How to apply:** write lane briefs to a durable directory (`~/memcap-work/...` or `~/sig-lanes/...`), never only to the scratchpad. Reviewer briefs in `~/sig-lanes/local/waveL/` survived for exactly this reason.

Related: [[the-session-scratchpad-is-shared-by-every-subagent]] [[hosted-ci-down-until-december-2026]]
