# ADR-034: AI Chat Companion — Cross-App Architecture

## Status
Proposed (amended 2026-07-05)

## Date
2026-05-10

## Context

Conduction maintains ~13 Nextcloud apps (opencatalogi, openconnector, docudesk, decidesk, launchpad, softwarecatalog, larpingapp, zaakafhandelapp, procest, pipelinq, openregister itself, plus the ExApp sidecar wrappers). Every one of them repeatedly faces the same product question: *how do users get AI help in-context, on whatever page they're on, without switching to a separate chat app?*

Today each app either:

- has no AI surface at all; or
- has a bespoke AI panel inconsistent with siblings; or
- hard-links to OpenRegister's full-page chat at `/apps/openregister/chat`, losing the user's context (which object, which register, which page) at the redirect boundary.

OpenRegister already owns the heavy machinery:

- **RAG**: `VectorEmbeddings`, `VectorSearchHandler`, `ContextRetrievalHandler` (hybrid semantic + keyword).
- **MCP server**: `McpServerController` exposing JSON-RPC 2.0 at `POST /api/mcp` with static `registers` / `schemas` / `objects` tools.
- **LLM provider abstraction** via LLPhant (OpenAI, Ollama, Fireworks).
- **Persistence** via the `Conversation`, `Message`, `Agent`, `Feedback` entities and a working `POST /api/chat/send` non-streaming chat endpoint.

What's missing is (1) a shared frontend primitive every app can mount in two lines, (2) a way for apps to push "what the user is looking at right now" through to that machinery, and (3) a way for apps to register their own MCP tools so the AI can actually act on the surfaces it sees — while preserving the standing rule that apps like `launchpad` MUST NOT acquire an install-time dependency on OpenRegister.

The architecture below was decided in a clarifying-questions session and codified in the openspec change `ai-chat-companion`. This ADR promotes those decisions to the org-wide ADR set so downstream specs and future per-app pilots can reference one canonical source.

This ADR is the **AI / MCP slice** of [adr-022-apps-consume-or-abstractions.md](adr-022-apps-consume-or-abstractions.md). It refines ADR-022 for one specific abstraction (AI chat) without altering the principle ADR-022 codifies.

## Decision

### 1. The widget lives in `@conduction/nextcloud-vue`, mounted via `CnAppRoot`

A new component family in `@conduction/nextcloud-vue` (Vue 2) — `CnAiCompanion`, `CnAiMessageList`, `CnAiInput`, `CnAiHistory`, with a `useAiContext()` composable — ships the floating action button + chat panel. Apps that import the shared library get the widget for free without acquiring an install-time PHP/composer dependency on the chat backend app (OpenRegister originally; Hermiq after "Amendment 2026-07-05" below).

The widget probes a known chat health endpoint at mount — the app named by `nextcloud-vue`'s `chatAppId` config, see "Amendment 2026-07-05" — and renders nothing (no FAB, no panel, no console warning above `info`) when the probe fails. This preserves the existing rule that consuming apps like `launchpad` carry only a runtime HTTP dependency on the chat backend, never an install-time one.

### 2. Hermiq is the sole orchestrator; OpenRegister provides the RAG substrate and the MCP tool registry

The widget calls the chat backend's HTTP API at runtime (OpenRegister originally; Hermiq after "Amendment 2026-07-05", selected via `nextcloud-vue`'s `chatAppId`). Hermiq owns response generation — its `ContextRetrieval` step queries OR's vector/RAG substrate as data — the multi-turn tool loop, LLM provider selection (LLPhant), and conversation/agent persistence. OpenRegister provides the substrate Hermiq's engine consumes: vector embeddings + semantic/hybrid search (`VectorEmbeddings`, `VectorSearchHandler`, `ContextRetrievalHandler`) and the MCP tool registry (`ToolRegistry`/`McpToolsService`, the `IMcpToolProvider` ABI of Decision 3 below — unchanged) via a small, additive OR-exposed read/invoke facade. The Nextcloud Task Processing API (`OCP\TaskProcessing\IManager`) is NOT called by the widget directly; if a deployment ever wants Task Processing, Hermiq adds it as a fourth provider driver (`nextcloud`) in its own LLM provider factory, alongside OpenAI / Ollama / Fireworks. The widget contract does not change in that scenario.

### 3. Per-app MCP tools register via an in-process PHP interface — opt-in

OpenRegister publishes a PHP interface `OCA\OpenRegister\Mcp\IMcpToolProvider`. Apps that want to expose tools to the AI implement it and declare the implementation via Nextcloud's standard service container or `info.xml`. OR's `McpToolsService` enumerates implementations in-process per turn (no extra HTTP hops). Tool IDs MUST be namespaced as `{appId}.{toolName}`; `McpToolsService` mechanically rejects any descriptor whose prefix does not match the provider's owning app id, so cross-app collisions are impossible.

The existing static `registers` / `schemas` / `objects` tools migrate onto the same contract as built-in providers (`getAppId() === 'openregister'`, ids `openregister.registers`, `openregister.schemas`, `openregister.objects`).

Apps that publish tools acquire a PHP install-time dependency on OR (the interface lives in OR's namespace). This is opt-in: apps that only consume the widget at runtime — including `launchpad` per the standing rule — stay completely decoupled.

### 4. `CnAiContext` flows via Vue 2 provide/inject from `CnAppRoot`

`CnAppRoot` `provide()`s a reactive object under the symbol `cnAiContext`. The shape is:

```ts
interface CnAiContext {
  appId: string
  pageKind: 'index' | 'detail' | 'dashboard' | 'chat' | 'settings' | 'custom'
  objectUuid?: string
  registerSlug?: string
  schemaSlug?: string
  route?: { path: string, name?: string, params?: Record<string, string> }
}
```

`CnIndexPage` / `CnDetailPage` / `CnDashboardPage` push reactive overrides because they already know what they are rendering. The widget injects via a published `useAiContext()` composable that returns the reactive reference. This matches the existing `CnAppRoot` provide pattern (`cnManifest` / `cnCustomComponents` / `cnTranslate` / `cnOpenUserSettings`). Apps that don't use the `Cn*Page` wrappers can provide the override manually.

### 5. One global thread per (user, agent); context is per-message metadata

`Conversation` is an OR object in the **`hermiq` register** (moved from OR's own database table — see "Amendment 2026-07-05"), owned and queried by Hermiq's engine — a single thread per `(userId, agentId)` pair. Each `Message` object carries a JSON `context` property that records the active `CnAiContext` snapshot plus a `capturedAt` ISO-8601 timestamp at the moment the message was sent. Context never forks the thread; navigating to a different object continues the same conversation.

Hermiq's engine MAY consult `Message.context` to pre-filter results when querying OR's RAG/MCP substrate — not enforced by this contract. Manual "Start new chat" + a history browser live in the widget UI.

### 6. Streaming via SSE on a new endpoint; six-event envelope

The chat backend named by `chatAppId` (Hermiq by default after "Amendment 2026-07-05"; OpenRegister during its compat window) exposes a new authenticated endpoint `POST /index.php/apps/{chatAppId}/api/chat/stream` that accepts the same request body shape as the existing `POST /api/chat/send` and responds with `Content-Type: text/event-stream` (Server-Sent Events). The envelope has exactly six event types:

| Event type | When emitted |
|---|---|
| `token` | Each LLPhant streaming token chunk |
| `tool_call` | LLM requests a tool invocation |
| `tool_result` | After the tool runs (carries `isError` flag for failures) |
| `heartbeat` | Every 15s while the stream is open and no other event has fired — defeats reverse-proxy idle timeouts during slow tool loops |
| `final` | Single terminal event on success |
| `error` | Single terminal event on failure |

Either exactly one `final` or one `error` event closes every HTTP 200 response. Non-streaming providers (Fireworks streaming parity is unverified at the time of this ADR — tracked as a spike in the source change) degrade gracefully: zero `token` events plus one `final` event carrying the full text. The existing `POST /api/chat/send` non-streaming endpoint stays unchanged and serves as the contractual fallback if SSE through Apache + `mod_php` / PHP-FPM proves infeasible end-to-end.

### 7. Authentication flowthrough on every MCP tool call

Every `IMcpToolProvider::invokeTool()` invocation MUST run with the current Nextcloud session user's permissions; `McpToolsService` MUST NOT impersonate, elevate, or substitute a service account. Implementations that return or mutate objects MUST perform per-object authorisation checks before responding — mirrors [adr-005-security.md](adr-005-security.md) Rule 3 (IDOR / OWASP A01:2021). The widget passes the session cookie unchanged; the chat backend's controller middleware handles auth the same way OR's did originally for `/api/chat/send` (see "Amendment 2026-07-05" for the backend move).

## Consequences

### Positive

- **One AI surface across 13 apps.** Mount the widget once in a shared library; every app gets context-aware AI for free.
- **No fragmentation of the AI stack.** Orchestration, LLM provider selection, and persistence live in one engine (Hermiq); the RAG and MCP substrates that engine consumes live in one place (OR) — see "Amendment 2026-07-05". Cross-app analytics ("how often does the AI answer questions about meetings?") are answerable because every user message lives in one schema.
- **Apps stay decoupled at install time.** `launchpad` and any future BI surface use the widget without acquiring an OR composer dep. The "launchpad must not depend on OR" rule is preserved.
- **Per-app MCP tools without HTTP fan-out.** Apps that want to publish tools implement a PHP interface; OR enumerates in-process. No N-HTTP-calls-per-turn cost, no extra auth surfaces.
- **Streaming UX where providers support it.** OpenAI and Ollama stream cleanly; non-streaming providers degrade to a single `final` event without breaking the contract.
- **Mechanically collision-free tool ids.** `{appId}.{toolName}` namespacing enforced by `McpToolsService` means two apps cannot accidentally register the same tool name.

### Negative

- **The chat backend becomes a runtime dependency for the widget.** Apps that import the widget acquire a runtime expectation that the backend named by `chatAppId` (Hermiq by default; OR during the compat window — see "Amendment 2026-07-05") is reachable. Mitigated by the no-render fallback: a missing backend means an absent widget, not a broken app.
- **SSE through Apache + `mod_php` is unverified at ADR-acceptance time.** Output buffering (`mod_php` flush, `mod_deflate`, FastCGI, reverse-proxy buffering) can collapse the stream. The source change carries a mandatory spike before the orchestrator's spec opens; if SSE proves infeasible end-to-end, the contractual fallback ladder (chunked HTTP → long-poll → degrade to `/api/chat/send`) covers it.
- **LLPhant streaming parity varies by provider.** Confirmed: OpenAI, Ollama. Fireworks: unverified — handled by the non-streaming-provider clause of the envelope.
- **`IMcpToolProvider` is a PHP install-time coupling for opting-in apps.** Apps that publish tools take a composer dep on OR. Acceptable because publishing tools is opt-in and value-add, not a precondition for using the widget. If a future non-OR-dependent app needs to publish tools, the interface can be extracted into a thin standalone composer package without breaking implementers.
- **One global thread per user can grow long.** No automatic thread rotation. Mitigated by the manual "Start new chat" action and the existing history browser.

### Migration

- This ADR ships alongside the openspec change `ai-chat-companion` in hydra. It is `Proposed` at merge of that change and `Accepted` at archive.
- Two downstream specs will land the implementations:
  - `openregister/openspec/changes/ai-chat-companion-orchestrator` (`kind: code`) — `IMcpToolProvider` interface, `McpToolsService` provider-discovery refactor, built-in providers for the existing static tools, the SSE endpoint, the `Message.context` migration.
  - `nextcloud-vue/openspec/changes/ai-chat-companion-widget` (`kind: code`) — the Vue component family, the `useAiContext()` composable, the `CnAppRoot` / `CnIndexPage` / `CnDetailPage` / `CnDashboardPage` wiring.
- Per-app pilots open as their own per-app changes after the two downstream specs ship. Recommended first pilot: `opencatalogi` (richest detail pages, strongest signal for context push).
- Existing OR full-page chat at `src/views/chat/ChatIndex.vue` is untouched in the chain; refactoring it onto the new shared primitives is tracked as a follow-up issue.
- Rollback: a `git revert` on the hydra commit removes the ADR + spec. Downstream specs that reference this ADR pause until the contracts are re-landed; no live system reverts behaviour because no executable code ships at the contract layer.

## Amendment 2026-07-05

**Hermiq becomes the sole orchestrator; OpenRegister becomes the RAG + MCP-registry substrate it consumes.** Decisions 2 and 5 above are amended in place; this section records the rationale, the concrete mechanism, and the pointers to the source design. Decisions 1, 6, and 7 keep their original shape but are updated in place for the backend identity change (widget install-time independence, the SSE route, and auth flowthrough respectively).

### Rationale

- **A true ADR-022 leaf.** Under the original Decision 2, Hermiq — a Nextcloud app meant to be a thin leaf over OpenRegister per hermiq ADR-001 — had no home for its own agent loop; the agent engine lived in OR while Hermiq only added scheduling and management UX around it. That left Hermiq's core product surface (chat, agents) running on someone else's code. Flipping ownership to Hermiq makes it consume only generic OR abstractions (object storage, RBAC, audit, vectors, tool registry) — the ADR-022 shape every other leaf app follows.
- **One engine, one home.** Both OR and Hermiq had reasons to run an agent/tool/LLM loop; the fleet's "one write path / shared abstraction" principle says pick one. Hermiq is now that one home; OR stops being a second, competing engine.
- **OR#269 dissolves.** The blocker tracked as OR#269 ("Ollama tools 400") sat in OR's LLPhant tool-calling path — a cross-repo dependency that stalled Hermiq's own `agent-memory` / `skills-catalog` / `nc-native-tools` work. Moving the LLM provider layer into Hermiq turns it into an ordinary Hermiq-internal bug, fixed on Hermiq's own cadence.

### Mechanism

- The `CnAiCompanion` widget contract stays a **thin Vue widget with no install-time PHP dependency** for consuming apps — Decision 1 is unchanged in kind. What changes is which app answers its runtime HTTP calls: `@conduction/nextcloud-vue` gains a `chatAppId` config/prop at the hardcoded call sites the plan calls its "4-file choke point" (`useAiChatStream.js:24-25,358`, `CnAiCompanion.vue:40`, `CnAiHistoryDialog.vue:134`), and the widget's health-probe, chat, streaming, conversation, and agent calls all resolve against `/apps/{chatAppId}/api/chat/*` (mirrored at `/apps/{chatAppId}/api/{chat,conversations,agents}`, including the Decision 6 SSE stream).
- **Default flip:** `chatAppId` defaults to `openregister` today and flips to `hermiq` on a coordinated `@conduction/nextcloud-vue` version bump, so the 17 consuming apps pick up the new default on their next rebuild rather than one-by-one.
- **Compat window:** OpenRegister keeps `/api/chat/*` and `/api/agents` as thin `308`/proxy routes to Hermiq for **at least one release** after the flip, so apps still pinned to an older `nextcloud-vue` keep working during the transition. Deleting OR's runtime code, routes, and its now-superseded chat/agent tables is a later, separate step.
- **Persistence:** per amended Decision 5, `Conversation`/`Message`/`Agent`/`Feedback` move from OR's own database tables to OR objects in the **`hermiq` register** — a data-migration repair step preserves uuids/owner/organisation before the old tables are dropped.

### Pointers

- **hermiq ADR-001** (`hermiq/openspec/architecture/adr-001-agent-boundary.md`) is amended in the same change set: its ownership table flips from "OpenRegister owns agent execution, tools, LLM, governance/audit, memory & skill storage" to "Hermiq owns agent execution, the tool loop, LLM providers, conversations, skills/memory/context" — Hermiq remains an ADR-022 leaf, now consuming only generic OR abstractions.
- **`SPECTR-NEXTCLOUD-PLAN.md`** §7 ("Workstream E — Agent-core OR → Hermiq") is the source design this amendment codifies: what stays in OR (§7.2), the ~11.6k LOC move and its Hermiq destination (§7.3), and the 7-step migration sequence (§7.4) referenced above.

## Related

- **[adr-022-apps-consume-or-abstractions.md](adr-022-apps-consume-or-abstractions.md)** — the principle this ADR specialises. MCP discovery is already in ADR-022's abstraction table; this ADR defines the cross-app contract for it.
- **[adr-005-security.md](adr-005-security.md)** — Rule 3 (per-object IDOR check) is operationalised by Decision 7 above.
- **[adr-032-spec-sizing-and-chaining.md](adr-032-spec-sizing-and-chaining.md)** — the chain pattern this ADR's source change follows (`kind: config` head, two `kind: code` downstream specs).
- **[adr-004-frontend.md](adr-004-frontend.md)** — Vue 2 + Pinia + `@conduction/nextcloud-vue` rules the widget implementation conforms to.
- **[adr-017-component-composition.md](adr-017-component-composition.md)** — self-contained component rule applies to the new `CnAi*` family.
- **Source change**: `hydra/openspec/changes/ai-chat-companion/` — proposal, spec, design, tasks for this ADR.
- **hermiq ADR-001** (`hermiq/openspec/architecture/adr-001-agent-boundary.md`) — amended alongside this ADR; flips its ownership table so Hermiq (not OR) owns agent execution, tools, LLM, and governance, matching Decision 2 above.
- **`SPECTR-NEXTCLOUD-PLAN.md`** §7 ("Workstream E — Agent-core OR → Hermiq") — the source design for "Amendment 2026-07-05" above.

## Ownership

- The Hermiq team owns Decisions 2, 5, and 6 (orchestrator, persistence, streaming) as of "Amendment 2026-07-05".
- The OR team owns Decisions 3 and 7 (interface, auth) plus the RAG/MCP substrate Decision 2 names — the `IMcpToolProvider` ABI and its enumeration stay OR's regardless of who calls it (see hydra ADR-035).
- The `nextcloud-vue` library maintainers own Decisions 1 and 4 (widget package, provide/inject contract) plus the `chatAppId` config introduced by the amendment.
- Each consuming app's maintainers own mounting the widget and (optionally) implementing `IMcpToolProvider`.
- Hydra reviewers enforce the ADR at code-review time: tool-id namespacing on PRs to OR, runtime-only backend dep on PRs to `nextcloud-vue`, semantic auth on every new `IMcpToolProvider` implementation.
