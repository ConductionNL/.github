---
name: lease-holder-ids-collide-between-local-agents
description: "Local agents that lease on the sig-pipeline state branch share one holder-id file by default (~/.sig-pipeline-id), so a release runs as the wrong holder and silently does nothing; each agent needs its own ST_ME_FILE"
metadata:
  type: reference
  node_type: memory
  hub: hub_agent-orchestration
  visibility: public
---

`bin/state.sh` on the state branch sets `ST_ME_FILE=${ST_ME_FILE:-$HOME/.sig-pipeline-id}`. That default is one file for every local session and sub-agent. On 30 Nov 2026 all three launchpad local leases showed the same dead holder after a laptop crash. An agent's holder-id file in the session scratchpad was overwritten by another agent 9 s later, so its `lease_release` ran as the wrong holder and silently did nothing.

Rule: every local agent runs `export ST_ME_FILE=<its own clone dir>/sig-id-<slug>` before `source bin/state.sh`, and uses that export for every lease call. The local brief `~/sig-lanes/briefs/takeover-brief.txt` carries the rule.

Also on 30 Nov 2026: a laptop reboot wiped /tmp, including the session scratchpad with the local agent briefs. The briefs were rebuilt from the transcript's heredocs, and durable copies now live in `~/sig-lanes/briefs/`.

Related: [[the-session-scratchpad-is-shared-by-every-subagent]]
