---
name: ai-chat-companion-end-to-end
description: All four PRs landed; real LLM round-trip works in decidesk via Playwright. Architecture from hydra ADR-034 fully exercised.
originSessionId: fc5c3de6-f965-4d82-8801-9f4d589342d7
metadata:
  type: project
  node_type: memory
  hub: hub_programmes
  visibility: public
---
End-to-end demonstrated 2026-05-11: typing in the decidesk chat panel produces a streamed qwen3.5 response from Ollama via the OR SSE endpoint, the widget renders both bubbles.

**Why:** validation that the 3-spec chain (hydra ADR-034, openregister orchestrator, nextcloud-vue widget) plus the decidesk MCP provider works as designed under realistic conditions.

**How to apply:** when any of these are touched, ensure the cumulative shape still holds:

1. Widget body: `{ message, content, context, newThread }` — `message` is the canonical field OR reads; `content` is kept as alias for rollout safety (nc-vue PR #201).
2. OR ChatStreamController: when widget omits `agentUuid` + `conversationUuid`, fall back to `AgentMapper::findAll(limit: 1)` for the user's first agent (OR PR #1466).
3. SSE `final` event: must populate `messageId` from `MessageHistoryHandler::storeMessage()`'s returned Message entity (`$assistantStored->getId()`) — propagated via `ChatService::processMessage`'s return array.
4. Widget `useAiChatStream::final` handler: when `state.currentText === ''`, seed from `parsed.fullText` (non-streaming-provider degradation path) — nc-vue PR #199.
5. Widget `finalise(messageId)`: synthesise a `client-<ts>-<rand>` id when the server's messageId is empty.
6. LLPhant Ollama vendor patch: inject `think: false` + `keep_alive: -1` in `OllamaChat::sendRequest`'s `$json` (5× speedup on qwen3 family; no idle-unload wedge).
7. ResponseGenerationHandler + ConversationManagementHandler: guard `new OpenAIChat($config)` with `if ($chatProvider !== 'ollama')` — OllamaConfig type-errors against OpenAIChat's constructor.

**Pending hygiene work:**

- Open upstream LLPhant PR to add `think` + `keep_alive` as proper modelOptions (then remove the vendor patch).
- Apply `OLLAMA_KEEP_ALIVE=24h` systemd drop-in as a daemon-level backstop.
- Bump and publish a new `@conduction/nextcloud-vue` beta tag so decidesk can bump its dep and close [decidesk#171](https://github.com/ConductionNL/decidesk/issues/171) via a clean PR (not via local `file:` link).

**Verified screenshots:** `browser2-decidesk-initial.png` (hex FAB), `browser2-end-to-end-llm.png` (user + assistant bubbles).
