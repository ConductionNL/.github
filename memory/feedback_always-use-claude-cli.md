---
name: always-use-claude-cli
description: LLM scripts must use Claude CLI (supports OAuth), never Anthropic API directly (requires API key we don't have)
metadata:
  type: feedback
  node_type: memory
  hub: working-style
  visibility: public
---

Always use `claude -p` CLI for LLM tasks in scripts, never the Anthropic Messages API directly.

**Why:** We only have OAuth tokens (sk-ant-oat01), not API keys (sk-ant-api). The Anthropic API requires API keys. Claude CLI supports OAuth tokens via CLAUDE_CODE_OAUTH_TOKEN env var.

**How to apply:** In scripts like `clean_features_llm.py`, `generate_schemas.py`, `redistribute_general.py`, `classify_features_llm.py` — always use:
```python
env['CLAUDE_CODE_OAUTH_TOKEN'] = token
result = subprocess.run(['claude', '-p', prompt, '--model', 'haiku', '--max-turns', '1', '--no-input'], env=env)
```
Never use `urllib.request` to call `api.anthropic.com` directly.
Use `--no-input` flag to prevent interactive prompts.
