---
name: an-agent-type-without-write-tools-given-a-build-brief-changes-nothing
description: "A dossiq integration batch sent to a read-only agent type (21 Oct 2026) came back as a report and changed nothing; lanes that commit, push or open PRs must be launched as a type with Edit/Write/Bash."
metadata:
  type: reference
  node_type: memory
  hub: hub_agent-orchestration
  harvested_from: e7f5038b-4a0d-433d-b9dd-e4a887517d1d.md
  harvest_run: 2026-11-23-0900
  visibility: public
---

On 20-21 Oct 2026 the next dossiq batch "hadn't started": it had been handed to an agent type that turned out to be read-only (Explore-style, no Edit/Write). It returned findings (procedure pages outside settings) but built nothing, and the batch lost a cycle until a new general agent rebuilt it on nc-vue 2.114.0.
**How to apply:** match the subagent_type to the job: read-only types (Explore, memory-scout, Plan) for audits and lookups only; general-purpose/claude for lanes that edit, commit, push or open PRs. When a lane reports "done" but no branch or PR exists, check its type first.

Related: [[a-new-claude-agent-type-loads-only-in-a-new-session]] [[use-more-subagents-to-go-faster]]
