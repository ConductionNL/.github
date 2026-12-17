---
name: nextcloud-assistant-rbac-is-appapi-impersonation-with-no-scopes
description: "Nextcloud Assistant (NC 35, assistant 4.0.0, context_agent 2.8.0) enforces access by AppAPI impersonation with a god-credential app secret and no scopes; its MCP client is one global outbound config with no per-user auth, and its skills API projects frontmatter on list but not on load"
metadata:
  type: reference
  node_type: memory
  hub: hub_platform
  harvested_from: 2de96f13-c99e-4aeb-a254-c4defcf4624e.md
  visibility: public
---

Researched from source and tested live on NC 35.0.1 RC1, 2026-09-22.

**RBAC = impersonation.** A TaskProcessing task carries `userId`; context_agent calls `nextcloud.set_user(userId)`; nc_py_api sends `EX-APP-ID` + `AUTHORIZATION-APP-API: base64(userId:appSecret)`; `AppAPIService::validateExAppRequestToNC` checks the secret and calls `userSession->setUser()`. Every call is then an ordinary request as that user. No scope system exists anywhere in `nextcloud/app_api`; no per-user consent. Governance = instance-wide per-module `tool_status` switch plus a per-tool `safe`/`dangerous` flag enforced by LangGraph `interrupt_before`. PR context_agent#236 (Marcel Klehr, Sept 2026) replaces that with ImpulseRadius (`SELF < INDIVIDUALS < GROUP < EXTERNAL`) + `destructive` + `always_confirm`; MCP tools default to EXTERNAL, so every MCP call would prompt.

**MCP.** Client lives only in context_agent `ex_app/lib/all_tools/mcp.py` (37 lines): one appconfig key `mcp_config`, streamable_http only, per-user tokens unsupported, every tool forced dangerous. context_agent also serves its own tools at `/index.php/apps/app_api/proxy/context_agent/mcp/`. No MCP in server core, and no way for a PHP app to register a tool (context_agent#161 asks for it). MCP `ToolAnnotations` defaults: `readOnlyHint false`, `destructiveHint true`, `openWorldHint true`, so honouring annotations keeps fail-closed.

**Skills (assistant 4.0.0, `AgentSkillsService`).** Files at `{user}/Assistant/Context Agent/Skills/<name>/SKILL.md`; memories at `Context Agent/Memories/*.md`; admin global library via `global_skills_admin_uid`. `listSkills` returns only `name`/`description`; `loadSkill` returns the raw file (every frontmatter key reaches the model); `storeSkill` rebuilt frontmatter from name+description and DESTROYED other keys. Our fix: issue nextcloud/assistant#657, PR #658 (preserve on write with the `+` union so integer YAML keys are not renumbered by `array_merge`; project on read). OCS has no delete, WebDAV `DELETE` works. Symfony YAML quotes multi-word values.

**Corrected diagnosis, do not repeat:** I claimed context_agent#105 (per-user MCP config 403) was `DeclarativeManager::getSectionType()` ignoring `$formId`. Wrong: `registerSchema()` rejects duplicate field ids across an app's schemas (`testRegisterSchemaWithDuplicateFields`). Real cause unknown.

Related: [[hermiq-nextcloud-hermes-port]] [[nextcloud-ai-contribution-policy]] [[show-upstream-issue-and-pr-text-before-posting]] [[a-hermiq-agent-on-nextcloud-assistant-text2text-has-no-tools]]
