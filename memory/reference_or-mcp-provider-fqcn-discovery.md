---
name: or-mcp-provider-fqcn-discovery
description: "OR discovers a per-app MCP IMcpToolProvider by FQCN convention, not the service alias"
metadata:
  node_type: memory
  type: reference
  originSessionId: 4bab192c-7322-425b-9b06-72d2f35d21ae
  hub: or-gotchas
  visibility: public
---

To expose an app's capabilities as agent/MCP tools, implement
`OCA\OpenRegister\Mcp\IMcpToolProvider` (`getAppId()`, `getTools()` → `[{id,name,description,inputSchema}]`,
`invokeTool(id, args)`). OR's `McpToolsService.collectPerAppMcpProviders` iterates every
installed app and tries, in order:
1. service alias `OCA\OpenRegister\Mcp\IMcpToolProvider::<appId>`,
2. FQCN `OCA\{ucfirst(appId)}\Mcp\{ucfirst(appId)}ToolProvider`,
3. FQCN from the `<namespace>` in info.xml (if it differs from ucfirst).

**Gotcha:** candidate 1 (the alias registered via `registerServiceAlias` in the app's
`register()`) is NOT resolvable from OR's container — it fails "Class ...::<appId> does not
exist". Real apps resolve via candidate 2/3 (FQCN autowiring). So the provider class MUST
be named `{Namespace}ToolProvider` (e.g. `HermiqToolProvider`, `OpenCatalogiToolProvider`) —
a differently-named class (e.g. `NcNativeToolProvider`) silently never registers.

Verify: `GET /apps/openregister/api/agents/tools` (ToolRegistration list) — your `appid.*`
tool ids should appear. Direct invoke via MCP JSON-RPC `POST /apps/openregister/api/mcp`:
`initialize` (grab `Mcp-Session-Id` response header) → `tools/call`. Rules: each tool id
MUST be `{appId}.` prefixed (mismatches dropped); `invokeTool` MUST authorise per-object
(scope to the acting user — no impersonation) BEFORE data access and NEVER throw (return
`['error'=>['code','message']]`). NOTE: Ollama LLM tool-CALLING is blocked (OR#269, 400) —
but the MCP tools/call path itself works. See [[hermiq-nextcloud-hermes-port]].
