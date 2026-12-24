---
name: nextcloud-native-ai-does-not-replace-hermiq-and-openregister
description: "Research of 1 Dec 2026 on moving our AI to Nextcloud's own: it has RAG, an agent and MCP, but no group ACLs, per-agent grants or tool-call audit; advice is to keep hermiq and OpenRegister and make Nextcloud's agent one more client"
metadata:
  type: reference
  node_type: memory
  hub: hub_platform
  harvested_from: f237dab1-dc9e-4d4e-a88a-71e8dbc31bf6.md
  harvest_run: 2026-12-14-0900
  visibility: public
---

Ruben asked whether our AI dependency could move from hermiq and OpenRegister to Nextcloud. Full report with sources: `~/memcap-work/ai-research/nextcloud-native-ai.md`. This is advice; Ruben had not ruled on it or on the spike by 5 Dec 2026.

- **Nextcloud offers:** Context Chat 5.6.0 (RAG, NC 32+), Context Agent behind Assistant 4.2.0, MCP in both directions. All need Docker ExApps through AppAPI.
- **Already shared:** hermiq sends LLM calls through TaskProcessing by default and registers as a provider for `core:contextagent:interaction`. OpenRegister is a Context Chat content provider (opt-in per schema with `x-openregister-contextchat`, zero apps use it) and a unified-search provider, which Context Agent already uses as a tool.
- **Could move:** RAG over files. **Hybrid:** RAG over OpenRegister objects, because Context Chat takes per-user id lists only, no groups and no multi-tenant; our provider submits only objects the `public` group may read.
- **Stays:** tool catalog, RBAC and audit (OpenRegister); grants, approvals, kill switch, skills, evals, flows, schedules, Talk (hermiq).
- **Blocker:** an MCP server configured by the admin runs every call under one shared identity, which breaks "an agent acts as its caller" (ADR-132). Only per-user MCP servers with the user's own app password fit.
- **Not verified:** whether OpenRegister's `/api/mcp` accepts Context Agent's `Bearer <app-password>` as that user. Proposed as the first test of a two-day spike on NC 35, before amending ADR-136 (hydra#812).

Related: [[nextcloud-assistant-rbac-is-appapi-impersonation-with-no-scopes]], [[a-hermiq-agent-on-nextcloud-assistant-text2text-has-no-tools]], [[hermiq-nextcloud-hermes-port]]
