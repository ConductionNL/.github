---
name: a-hermiq-agent-on-nextcloud-assistant-text2text-has-no-tools
description: "Running a hermiq agent through Nextcloud Assistant (provider nextcloud, core:text2text) gives generation only: text2text carries no tool contract, hermiq can be picked to serve itself, integration_openai rejects every model when the endpoint lists none, and several hermiq paths silently dropped the agent's provider or model"
metadata:
  type: reference
  node_type: memory
  hub: hub_platform
  harvested_from: 2de96f13-c99e-4aeb-a254-c4defcf4624e.md
  visibility: public
---

Chain proven on NC 35 on 2026-09-23: OpenRegister flow `hermiq.agent-step` -> hermiq agent (`provider=nextcloud`) -> TaskProcessing `core:text2text` -> `integration_openai` -> Ollama or Fireworks. Traps, in the order they bit (fixed on hermiq `feat/support-nextcloud-35` and `feat/assistant-agent-steps-and-github-tool`):

- `createNextcloudDriver()` returned `chat: null` by design and a guard refused `nextcloud` for any agent turn. The guard's real reason is streaming, so it now keys on the `StreamYieldChannel` (null = blocking flow/schedule caller) and the blocking path goes through `generateViaNextcloud()`.
- **Circular provider:** hermiq registers its own `hermiq:text2text`, so NC picked hermiq to serve hermiq ("The 'nextcloud' chat provider cannot back a Nextcloud TaskProcessing provider"). Pin the instance's `core:text2text` preference to `integration_openai-text2text`.
- **No tools on this path:** `core:text2text` has no tool contract, so the agent cannot call `load_skill` or MCP. Workaround: read the skill via the skills API and inject it into the prompt. Repo-touching steps ran through hermiq's own OpenAI-dialect tool loop instead (hermiq's MCP transport is per-run-token scoped, so it cannot be handed to Assistant as a long-lived client).
- `integration_openai` declares `model` as an Enum built from the endpoint's `/v1/models`; Fireworks lists zero, so the enum rejected EVERY value, including the admin's working default.
- hermiq agent `provider` was stored and shown but never read (every agent ran on the global provider); the contextagent surface dropped the agent's `model` with no log. Both fixed.
- The credential broker set no timeout, inheriting NC's 30 s: a reasoning model was cut at 30,025 ms and it read as a credential fault. Made per provider.
- Reasoning models (deepseek-v4p1-flash) spend `max_tokens` on reasoning and return empty `output`; 2000 was too low, 8000 worked. An empty answer counted as step success until a guard was added.
- An uncapped `getFile` tool result (22 kB file) blew the turn's context and the answer came back empty after 12 rounds. Fix: byte cap with an in-band `truncated` marker counted inside the cap, plus an `offset` so the rest is reachable (without it the agent correctly refused to edit a partly-read file).
- Prompts naming tools that do not exist (`github_get_file_contents`) made a build step "complete" having written nothing: validate prompt tool names against the registry.
- Fresh install: hermiq's seed repair steps (`SeedHydraTriageAgent`, `SeedHydraTriageFlow`) ran before its schemas existed, so the register came up with 0 schemas and no agents; enable openregister BEFORE hermiq, then re-run.
- hermiq flow nodes registered behind `class_exists()` in `register()` never fired (27 nodes, 0 from hermiq): `registerEventListener()` takes strings, so the guard only adds a load-order failure. See [[classexists-guard-at-register-silently-disables-features]].

Related: [[nextcloud-assistant-rbac-is-appapi-impersonation-with-no-scopes]] [[hermiq-llm-runner-exapp-deploy]] [[an-agent-handed-an-empty-value-invents-one]]
