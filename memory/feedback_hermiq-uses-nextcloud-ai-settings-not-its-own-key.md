---
name: hermiq-uses-nextcloud-ai-settings-not-its-own-key
description: "Ruben 2026-10-11: hermiq must use Nextcloud's AI (Assistant) settings via TaskProcessing; the LLM key goes once under Administration > Artificial intelligence (integration_openai pointed at Anthropic), not in hermiq's own credential screen"
metadata:
  type: feedback
  node_type: memory
  hub: working-style
  harvested_from: a2e60d1a-3f96-4267-9c36-db609fd6c69e.md
  harvest_run: 2026-10-26-0903
  visibility: public
---

Ruben, 2026-10-11: "hermiq moet gebruik maken van de instellingen van assistent". So hermiq does not hold its own LLM key.

Design built in hermiq #1150 (`feat/nextcloud-ai-taskprocessing`, open on 2026-10-16 waiting for a live test with a real key):
- With no hermiq-specific provider saved, hermiq uses provider `nextcloud`: chat runs `core:text2text:chat`, agent turns with tools `core:text2text:chatwithtools`, plain generation `core:text2text`, created with `appId=hermiq` as the acting user. hermiq stops registering itself as provider for the task types it consumes (no loop).
- No provider configured: hermiq says "Configure an AI provider under Administration settings > Artificial intelligence" instead of failing silently.
- Assistant 3.5.0's "Chat with AI" goes through hermiq's agent (`core:contextagent:interaction`); Ruben kept that.
- Key setup: `integration_openai` with service URL `https://api.anthropic.com/v1` (Anthropic's OpenAI-compatible endpoint), max tokens about 8000 (thinking models spend part of it), extra-parameters field empty.
- The earlier approach (organisation credential in OpenRegister's broker, OR #4548 / hermiq #1146) is parked as draft. Its finding still holds: the broker resolves "the current user", which background TaskProcessing jobs do not have.

**Why:** one place for model, key and quota shared by Assistant and hermiq.
**How to apply:** never ask Ruben to paste a key into hermiq's settings; point him at Admin > AI. Never paste keys into chat.

Related: [[a-hermiq-agent-on-nextcloud-assistant-text2text-has-no-tools]] [[hermiq-llm-is-a-personal-max-credential]]

**Merged from [[hermiq-uses-nextcloud-ai-settings-not-its-own-key]]:** Ruben's decision of 10 Oct 2026: hermiq uses Nextcloud's own AI settings; the Claude key goes once into Admin > Artificial intelligence via integration_openai pointed at api.anthropic.com/v1, and hermiq sends work as TaskProcessing tasks (hermiq#1150).

Decision Ruben made on 2026-10-10 (recovered on 2026-10-15 from session a2e60d1a, auto-titled "nc-vue release PR #1471: who merges it?"):
- hermiq uses Nextcloud's own AI settings, not its own credential store for this path.
- The Claude API key is entered once under Admin > Artificial intelligence, through `integration_openai` with its endpoint set to `https://api.anthropic.com/v1`.
- hermiq submits its work as TaskProcessing tasks, the same way Nextcloud Assistant does.
- Built by a helper agent as hermiq#1150. On 2026-10-12 a local test instance on `:8099` had hermiq (#1150 branch), Assistant 3.5.0, integration_openai 4.5.2 and OpenRegister enabled, with key, default model and max tokens still empty waiting for Ruben's key.

**Why:** one place for the AI key, shared with Assistant, instead of a per-app personal credential.
**How to apply:** for hermiq live AI tests or setup, configure the key in Nextcloud's AI admin settings; ask Ruben for the key, never invent or share a personal one. Watch the text2text traps (no tools, circular provider, empty model enum).

Related: [[hermiq-llm-is-a-personal-max-credential]], [[a-hermiq-agent-on-nextcloud-assistant-text2text-has-no-tools]]
