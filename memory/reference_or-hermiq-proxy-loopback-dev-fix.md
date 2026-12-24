---
name: or-hermiq-proxy-loopback-dev-fix
description: "OR->hermiq chat compat proxy fails in dev because NC blocks loopback + Apache isn't on :8080 inside the container; two-part fix"
metadata:
  node_type: memory
  type: reference
  originSessionId: 78f43279-c7e3-4c1f-986c-92330e3f6ec2
  hub: dev-environment
  visibility: public
---

The OR `ChatCompatMiddleware`/`ChatProxyHandler` (openregister#305) forwards
`/api/chat/*` to hermiq **server-side** via NC's HTTP client to
`http://localhost:8080/apps/hermiq/...`. In the dev container this fails two ways,
both logged as `[ChatProxyHandler] hermiq forward failed — falling back to local serving`:

1. `Host "localhost" violates local access rules` → NC blocks loopback by default.
   Fix: `occ config:system:set allow_local_remote_servers --value=true --type=boolean`.
2. `cURL error 7: Failed to connect to localhost port 8080` → Apache inside the
   `nextcloud` container listens on **:80 only**, not the host-published :8080.
   Fix (in-container, non-persistent): add `Listen 8080` to `/etc/apache2/ports.conf`
   and `*:8080` to the vhost `<VirtualHost *:80 *:8080>`, then `apache2ctl graceful`.

After both, the OR route returns hermiq's answer with the `Deprecation`/`Sunset`/
`Link: successor-version` headers, and the UI companion streams via
`POST /apps/openregister/api/chat/stream → 308 → /apps/hermiq/api/chat/stream 200`.

Related: the AI-companion default backend flipped OR→hermiq in nc-vue
(`DEFAULT_CHAT_APP_ID='hermiq'`, [[credential-appside-injection]] broker
pattern reused for the Claude provider). Enable hermiq engine for the test:
`occ config:app:set hermiq engine.enabled --value=true` +
`occ config:app:set hermiq llm --value='{...chatProvider:ollama...}'`.

## 07-15 flip wave — ALL MERGED
- **ncvue#219** `DEFAULT_CHAT_APP_ID='hermiq'` → **beta** (coordinated bump; consumers pick up on next lib bump+rebuild, ncvue#218 tracks). Live-verified UI→hermiq.
- **or#413** OR chat product surface decommissioned → **dev**: #305 proxy default-on (`chat.proxyTo` unset→hermiq, opt out with any other value), OR chat/agents SPA removed, `getChatStats` no-org leak fixed (returns zeros, never instance-wide). Full-suite green in `or-phpunit-83-full:local`; app-tests.yml red = known bare-container OCP-symlink baseline (not mine — no test refs removed components).
- **or#414** issue: full OR chat-engine deletion deferred (hermiq `MigrateAgentData` still reads legacy `openregister_agents/conversations/messages/feedback`).
- **Context-awareness BUILT+TESTED**: frontend `cnAiContext{appId,pageKind,objectUuid,registerSlug,schemaSlug,route}` (CnAppRoot provides; useAiChatStream sends `context:` in every body) → hermiq ChatController/ChatStreamController read it → Engine stores on Message → `ResponseGenerationHandler` injects "CURRENT APP CONTEXT (this is where the user is RIGHT NOW…)" prompt block. `ResponseGenerationHandlerTest` asserts present-with / absent-without. Carries IDENTITY not field VALUES → RAG reads content. User = server-side session (agent runs as owner).
- **hermiq#71** anthropic-agent-provider (spec→dev): `anthropic` chat provider, api-key `x-api-key` OR Claude Max OAuth `Bearer`+`anthropic-beta:oauth-2025-04-20`; Fireworks-style direct-HTTP via BrokerHttpClient (LLPhant AnthropicChat has no OAuth seam). 🔥 **credential scope: org (admin settings, API keys) vs personal (personal settings); Claude Max OAuth = PERSONAL-ONLY per Anthropic ToS — rejected at org scope, serves only its owner**. Model-policy via existing createChatDriver chokepoint.
- **hermiq#73** llm-cli-runner-exapp (spec→dev): OPTIONAL hardened Nextcloud **ExApp Docker sidecar** running the ACTUAL vendor CLIs (claude/openai/grok, one container) — non-root, egress=provider-API-hosts-only (no general internet), no NC/user/host file mounts, per-turn env-injected creds (Hydra-style). `executionMode:http(default)|cli`; cli dispatches assembled turn to runner `/run`, tool-exec + approval + redaction + model-policy + budgets STAY in hermiq engine (runner = LLM transport only). Closer to provider ToS than raw OAuth-HTTP. 🔥 **hermiq itself is in-process PHP, NOT an ExApp — this runner is a NEW separate ExApp.** Hydra uses `claude` CLI + `CLAUDE_CODE_OAUTH_TOKEN` env-file + 3-account rotation for Max weekly limits.
- **openbuild#169** agent-drives-action-menu test scenario → dev: virtual apps only (hybrid OUT of OpenBuild MCP scope — large JSON manifest); RAG first-class next to MCP (OR already supports RAG); assess which channel the agent uses per capability. Needs tool-capable provider to run.
- **hermiq docs**: `documentation` branch seeded from development + trigger aligned to fleet standard (`[documentation]` only, no cron) → CF `hermiq-docs` → hermiq.conduction.nl (deploy queued).

## 07-15 LIVE Claude test — path proven end-to-end; 2 real bugs fixed; blocked only by Anthropic rate limit
Ran a real chat through the anthropic provider (credential "Claud Temp Key" = `anthropic-oauth`, Claude Max personal token, model `claude-opus-4-8`). Surfaced + fixed two shipped bugs the specs' green tests missed:
- 🔥 **ModelPolicy schema enum gap** (hermiq#92, dev): `anthropic` was added to `LlmSettingsHandler::ALLOWED_CHAT_PROVIDERS` but NOT to the **modelpolicy schema** provider enum (`allowed[].provider` + `defaultModel.provider`) in `lib/Settings/hermiq_register.json` — so every Claude turn was blocked at the createChatDriver chokepoint with `ModelPolicyViolation: org does not permit provider 'anthropic'`, AND you couldn't PATCH a policy to add it (OR rejects with `should be one of…`). Fix = add anthropic to both enums, bump modelpolicy 0.1.0→0.2.0 + register 0.11.0→0.12.0. **Deploy to a running instance also needs the STORED OR schema updated** (register JSON is imported): `PUT /apps/openregister/api/schemas/{id}` with the enum + then PATCH the org's policy via `PUT /apps/hermiq/api/model-policy/{policyId}` adding `{provider:'anthropic',models:[]}`. The effective policy is ONE org-scoped object (`GET /api/model-policy/effective`); the index returns it duplicated N times.
- 🔥 **Anthropic tool-schema `[]` vs `{}`** (hermiq#93, dev, MERGED + regression tests): `ProviderFactory::buildAnthropicTools()` gave an argument-less tool `properties => []`; PHP `json_encode([])` → JSON array `[]`, and Anthropic Messages API 400s with `tools.N.custom.input_schema.properties: Input should be an object`. Fix = force empty/absent properties to `new \stdClass()` (→`{}`) + default missing `type` to `object`. **Classic PHP empty-assoc-array trap — any JSON-object field that can be empty needs stdClass, not [].**
- ✅ **Proven working**: credential resolve → broker `Authorization: Bearer` injection to api.anthropic.com → provider dispatch → model policy → tool-schema all pass; requests reach Anthropic and return a real `request_id`.
- 🔥 **Claude Max OAuth token is NOT ENTITLED to the raw Messages API — it is a hard refusal, NOT a usage limit.** Anthropic returns HTTP 429 `{"type":"error","error":{"type":"rate_limit_error","message":"Error"}}` — immediate, persistent, **still identical after 14h of zero usage**. Decisive evidence once headers were recoverable (below): the response carries `anthropic-organization-id` (so the token AUTHENTICATES and resolves to a real org), `x-should-retry: true`, `request-id`, but **NO `retry-after` and NO `anthropic-ratelimit-*` counters whatsoever**. A genuine quota 429 always carries those. Bare `"message":"Error"` + no counters + no reset = categorical refusal dressed as a rate limit. **Do NOT try to make it work** — the known workaround is spoofing the Claude Code client identity (system prompt/user-agent), which circumvents Anthropic's access control and breaks ToS. Sanctioned paths only: (1) a real **Anthropic API key** (`anthropic` provider, authMode `api_key`, `x-api-key`) for the direct HTTP provider; (2) the **CLI-runner ExApp** (hermiq#73/#75, `executionMode:cli`) running the official `claude` CLI — which is exactly why that ExApp was spec'd.
- 🔥 **`BrokerHttpClient::sendRequest()` DISCARDED every provider response header** (hermiq#94, dev) — hardcoded `['Content-Type'=>'application/json']` on the PSR-7 response it built, even though OR's broker faithfully returns `$response['headers']`. Destroyed `retry-after` + `anthropic-ratelimit-*`, making every 429 opaque and a quota limit indistinguishable from a refusal → the code told users "try again later" for a window that never resets. **The test stub encoded the SAME wrong contract (`status`+`body` only) — a fake disagreeing with the real receiver is why it hid** (same defect family as [[or-objectservice-findall-signature-and-fake-drift]]). Fixed: forward upstream headers minus transfer-scoped ones (content-length/content-encoding/transfer-encoding/connection/keep-alive — the broker already materialised+decoded the body). ⚠️ **Header-based inference is worthless until you verify nothing in your own stack strips them** — my first diagnosis read "no ratelimit headers" off a response OUR client had already stripped.
