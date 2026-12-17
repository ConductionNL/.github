---
name: openbuild-mcp-app-building-tools
description: "Building OpenBuild virtual apps through OpenRegister's MCP works end-to-end; session-id handshake required; version-default/orphaned-schema bug"
metadata:
  node_type: memory
  type: reference
  originSessionId: 78f43279-c7e3-4c1f-986c-92330e3f6ec2
  hub: or-gotchas
  visibility: public
---

You CAN build a virtual app entirely through MCP tool calls (no LLM needed — tests the capability surface independent of any provider/rate-limit). Verified live 07-15.

## Endpoint + handshake
- OpenRegister owns the MCP endpoint: `POST /apps/openregister/api/mcp` (JSON-RPC 2.0, Streamable HTTP). OpenBuild has NO MCP routes of its own — app-building tools are exposed THROUGH OR's MCP.
- 🔥 **`tools/list` returns 0 UNLESS you first `initialize` and reuse the `Mcp-Session-Id` response header on every subsequent call.** With a fresh session id, 48 tools appear. Headers: `OCS-APIRequest: true` + `requesttoken` + `Accept: application/json, text/event-stream`. Send `notifications/initialized` after initialize.
- Tiered discovery (no session needed): `GET /apps/openregister/api/mcp/v1/discover` (+ `/discover/{capability}`) — lists capabilities registers/schemas/objects/search/files/audit.
- Tool `name` values are human titles WITH SPACES (e.g. `"Create a new virtual app"`) — pass verbatim as `params.name` in `tools/call`. Results come back as `result.content[0].text` = a JSON string (double-parse). A tool-level failure is `{isError:true,error,message}` INSIDE that text with a 200 JSON-RPC envelope — not a JSON-RPC error.

## App-building tools (all through OR MCP)
List/Get virtual apps, Get virtual app manifest, **Create a new virtual app** (slug,name,preset), **Promote a virtual app version**, **Create or update a schema in a virtual app** (appSlug,slug,title,properties,required), **Create or update a page** (pageId,title,type∈dashboard|index|detail|form,route,config), **Add a widget to a page** (pageId,widgetType,widgetConfig), **Create or update a menu item** (id,label,route,order). All take `versionSlug` (default `development`).

Verified full flow: create app → add schema → add page → add widget → add menu item → confirmed all present in `GET /apps/openbuild/api/applications/{slug}/manifest?versionSlug=production`.

## 🔥 Bug found: versionSlug default mismatch + orphaned schema
- `preset:single` creates ONE version slugged **`production`** (NOT `development`). `dev-prod` (default preset) creates `development`.
- ALL the page/widget/menu/schema tools default `versionSlug:'development'`. So for a `single`-preset app they fail out of the box: page/widget/menu return `not_found: No version 'development' found`.
- 🔥 **The schema tool does NOT validate that the version exists** — with default `development` it happily created `mcp-test-app-development-task` (OR schema id 4551) for a version that doesn't exist, while page/widget/menu correctly reject the same default. Inconsistent validation → **orphaned schema** ([[orphaned-capability-defect-class]] flavour). Fix candidates: (a) tools should default versionSlug to the app's actual dev-or-only version, not the literal 'development'; (b) the schema tool must validate version existence like the page tool does.
- Check OpenBuild app versions: `GET /apps/openbuild/api/applications/{appSlug}/versions`.

## Companion agent selection + context-content bug (07-16)
- 🔑 **The AI companion widget sends NO agentUuid** (no agent picker in v1). hermiq `ChatStreamController::pickFallbackAgentForUser()` picks server-side = "first agent in register order the user can access" — arbitrary, and can land on a misconfigured agent (a `qwen2.5` one whose model isn't on the active provider → silent empty reply). Fixed with an app-config key `companion_agent_uuid` (hermiq#116): set it → the companion uses that agent; unset → old fallback. `occ config:app:set hermiq companion_agent_uuid <uuid>`. Verified: companion turn dispatched `model=claude-opus-4-8` (configured) instead of qwen2.5.
- 🔴 **OpenBuild injects a WRONG cnAiContext on app pages**: viewing app 513446da, the context carried objectUuid `94728a4c` (mismatched) and NO app name, so the AI (correctly) said it couldn't identify the app. Context injection WORKS (Claude received a snapshot) but OpenBuild populates the wrong object identity + omits the app name. Needs an OpenBuild fix so the AI can answer "which app/page am I on".

## Two distinct tests
- **A) direct MCP tool calls** (above) — proves the tool surface builds apps. Unblocked by LLM rate limits.
- **B) agent-driven** (openbuild#169) — an AI agent calls these tools to build. Needs a tool-capable provider; anthropic path is [[or-hermiq-proxy-loopback-dev-fix]] (Claude Max OAuth 429s — use an API key or the CLI-runner ExApp).
