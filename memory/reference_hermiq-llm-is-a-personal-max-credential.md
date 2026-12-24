---
name: hermiq-llm-is-a-personal-max-credential
description: "hermiq's LLM on :8080 is Ruben's personal Claude Max credential; persona chat suites cannot use it and the env has no API key"
metadata:
  node_type: memory
  type: reference
  originSessionId: c16bbb9a-fbd5-4a4c-8e6d-f8e40d55819f
  modified: 2026-09-30T09:05:05.699Z
  hub: dev-environment
  visibility: public
---

On the shared :8080 instance, hermiq's chat LLM is `anthropic`, `executionMode: cli`, credential `CLaudeMax` (OpenRegister credential 12aab9e9…, provider `anthropic-cli`, scope personal, owner admin). It is the ONLY credential in OpenRegister (checked 2026-09-30).

- hermiq resolves the token as the chatting user (`ProviderFactory::resolveCliToken`), and OpenRegister `CredentialBrokerService::loadAdmittedCredential` admits only the owner or explicit shares. So any suite that chats as a non-admin persona gets a 503. The learniq hermiq-ai-tooling live suite only "worked" earlier because an admin session cookie made every persona request run as admin.
- The env has NO Anthropic/OpenAI API key: Nextcloud Assistant / integration_openai are not installed on :8080, the compose `OPENAI_API_KEY` is a placeholder for local TGI, and `nc_app_context_agent` is an orphan from a gone stack.
- Sharing the Max credential with test users is against the anthropic-cli provider's own rule ("never share it across users"); ask Ruben, don't do it.
- Ruben 2026-09-30: leave hermiq-ai-tooling open rather than solve this. Throwaway :8090 is ready for it (see `~/memcap-work/lq-throwaway/RESUME.md`).

**How to apply:** before planning any live hermiq chat test with personas, ask Ruben for an API key first. Related: [[an-agent-handed-an-empty-value-invents-one]].
