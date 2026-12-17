---
name: or-agentic-ai-mcp-tools
description: "How OpenRegister's in-app AI chat calls app MCP tools (LLPhant), and 3 bugs fixed to make it work"
metadata:
  node_type: memory
  type: reference
  originSessionId: 747d1fed-881e-44ae-ba83-8b72e2264ea7
  hub: or-gotchas
  visibility: public
---

OpenRegister's in-app AI assistant (CnAiCompanion/CnAiChatPanel → POST `/apps/openregister/api/chat/stream` → ChatStreamController → ResponseGenerationHandler → ToolRegistry) is agentic: apps supply MCP tools via an `IMcpToolProvider` (e.g. `openbuild/lib/Mcp/OpenBuildToolProvider.php`, decidesk, opencatalogi), which `ToolRegistrationListener::bridgeMcpProviderTools()` wraps in `lib/Tool/McpProviderBridge` and registers in ToolRegistry as `appId.functionName` (must match regex `^[a-z0-9_]+\.[a-zA-Z0-9_]+$`). The agent's enabled tool ids (`oc_openregister_agents.tools` JSON) select which reach the LLM. This is the path for "ask OR's AI to build app things" — no external MCP client needed.

Three bugs blocked it (all fixed 2026-06-28, all in `openregister/lib/Service/Chat/ToolManagementHandler.php` except #1):
1. **Agent tool-id typo**: the seeded "Default Assistant" agent listed `openbuilt.*` (extra t) vs the provider's `openbuild.*` → tools never resolved → agent fell back to generic Q&A. Fixed in DB (`oc_openregister_agents`). Watch for this typo.
2. **requiredParameters as strings**: passed `$func['parameters']['required']` (name strings) as LLPhant `FunctionInfo`'s 5th arg, which must be `Parameter[]` → `ToolFormatter.php#51` "read property name on string". Fixed: map required names → the built Parameter objects.
3. **array/object params not converted**: passed raw JSON-schema `items`/`properties` instead of a string (array element type) or `Parameter[]` (object props) → `FunctionFormatter#83`. Fixed with a recursive `schemaToParameter()` + `propertiesToParameters()`.
   - **Free-form object guard**: an object param with NO sub-properties (e.g. upsertSchema's `properties:{type:object}`) serialises as `"properties": []`, which **Ollama rejects with `400 "Value looks like object, but can't find closing '}'"`**. schemaToParameter now downgrades a property-less object (and array-of-property-less-object) to `string` ("pass as a JSON object").

Verified live: with the openbuild tools enabled, OR's in-app AI calls `openbuild.upsertMenuItem` and creates a menu item end-to-end (screenshot petstore-ai-creates-menu.png shows the reply + a "Tool: openbuild_upsertMenuItem" chip). Note: Qwen on CPU is SLOW with many tool schemas (60s+); a small enabled-tool set is far more responsive for demos.

MCP can also be driven directly over HTTP (JSON-RPC) at `/index.php/apps/openregister/api/mcp` with Basic admin:admin — must `initialize` first, capture the `Mcp-Session-Id` response header, send `notifications/initialized`, then `tools/call` (tool name = display name e.g. "Create or update a menu item"). Menu-item route must start with `/`. Writes target the `development` version. [[openbuild-onboarding-editors]] [[ollama-qwen-setup]] [[llphant-ollama-think-false]]
