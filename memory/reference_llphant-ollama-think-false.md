---
name: llphant-ollama-think-false
description: Two composer-patches against theodo-group/llphant — (1) inject think:false + keep_alive:-1 on every Ollama call, (2) emit `{}` (not `[]`) for object-typed params with no nested properties so Ollama doesn't reject the tool schema.
originSessionId: fc5c3de6-f965-4d82-8801-9f4d589342d7
metadata:
  type: reference
  node_type: memory
  hub: hub_build-deps-e2e
  visibility: public
---
`theodo-group/llphant/src/Chat/OllamaChat.php::sendRequest` does NOT forward `think` or `keep_alive` in the HTTP body. For qwen3 / qwen3.5 / other thinking-mode models, omitting `think: false` causes the model to emit an invisible reasoning trace before the user-visible answer — Ollama strips it from `message.content` on return, but the GENERATION still runs at full token-count, ~5x slowdown (measured: 127 tokens / 27s vs 25 tokens / 5s for the same prompt).

Combined with the default 5-minute idle-unload (LLPhant also doesn't pass `keep_alive`), this stacks: every OR `/api/chat/send` triggers a thinking trace + risks a runner unload mid-generation = wedge symptoms.

**Now a proper composer-patch in OpenRegister** (since 2026-05-12, on the `integration/scholiq-deps-and-companion` branch / PR #1496 — not yet on `development`): `cweagans/composer-patches ^1.7` in `composer.json` `require` + `extra.patches."theodo-group/llphant"` → `patches/llphant-ollama-think-keepalive.patch`, which injects at the top of `sendRequest()`:

```php
$json = $json + ['think' => false, 'keep_alive' => -1];
```

`$json + [...]` only adds keys not already set, so per-call overrides still win. No-op for non-thinking models. `composer-exit-on-patch-failure: true` is set — a loud failure on a future LLPhant bump is the cue to drop the patch (once upstream exposes a per-call `keep_alive`/`think` model option, pass them via `modelOptions` natively instead).

Don't hand-edit `vendor/theodo-group/llphant/...` any more — `composer install` re-applies the patch. (Before 2026-05-12 it was a manual untracked vendor edit in the dev container only; that's superseded.)

**Second patch (2026-05-18, on `development` after PR #1536 was merged):** `patches/llphant-function-formatter-empty-object.patch` against `src/Chat/FunctionInfo/FunctionFormatter.php` — when a tool parameter is declared `type: 'object'` with no nested properties (e.g. OpenBuilt's `upsertSchema.properties`, `upsertPage.config`, `addWidget.widgetConfig` — free-form objects), the unpatched LLPhant emits `"properties": []` which Ollama rejects with `"Value looks like object, but can't find closing '}' symbol"` (misleading error, actually means: expected JSON object, got JSON array). The patch swaps the assignment to `$properties === [] ? new \stdClass() : $properties` so PHP json_encodes it as `{}`. Drop when LLPhant upstream emits empty `properties` as object.

Observed 2026-05-11 (think:false patch) and 2026-05-18 (empty-object patch) during AI chat companion testing. Upstream LLPhant PR still pending.

Quick reproducer:

```bash
# Slow (no think:false): generates 100+ tokens including reasoning, ~27s
curl -X POST http://localhost:11434/api/chat \
  -d '{"model":"qwen3.5-optimized:latest","messages":[{"role":"user","content":"hi"}],"stream":false,"tools":[]}'

# Fast (think:false): generates ~10-25 user-facing tokens, ~5s
curl -X POST http://localhost:11434/api/chat \
  -d '{"model":"qwen3.5-optimized:latest","messages":[{"role":"user","content":"hi"}],"stream":false,"tools":[],"think":false}'
```
