---
name: ollama-keep-alive
description: Set OLLAMA_KEEP_ALIVE=24h on the systemd unit to prevent mid-conversation idle-unload wedges. LLPhant doesn't pass keep_alive per-call.
originSessionId: fc5c3de6-f965-4d82-8801-9f4d589342d7
metadata:
  type: reference
  node_type: memory
  hub: dev-environment
  visibility: public
---
The host's Ollama (`/etc/systemd/system/ollama.service`) configures `OLLAMA_FLASH_ATTENTION=1`, `OLLAMA_KV_CACHE_TYPE=q4_0`, `OLLAMA_NUM_PARALLEL=1`, `OLLAMA_MAX_LOADED_MODELS=1`, `OLLAMA_GPU_OVERHEAD=0`. Daemon ships as a systemd service running as the `ollama` user.

The drop-in at `/etc/systemd/system/ollama.service.d/keep-alive.conf` adds `OLLAMA_KEEP_ALIVE=24h` so the model stays loaded across normal use.

**Why this matters**: LLPhant's `theodo-group/llphant/src/Chat/OllamaChat.php` does NOT forward `keep_alive` in its HTTP body, so per-call overrides aren't possible from OR's chat code. Without a long daemon-wide keep-alive, the model unloads after 5 minutes of idle and the next request races the unload → the runner gets stuck in "Stopping..." with GPU pinned at 99%. Symptom observed 2026-05-11 during AI chat companion testing: `/api/chat` hangs indefinitely while `/api/generate` works briefly after a fresh daemon restart.

Apply via:

```bash
sudo mkdir -p /etc/systemd/system/ollama.service.d
echo -e '[Service]\nEnvironment="OLLAMA_KEEP_ALIVE=24h"' \
  | sudo tee /etc/systemd/system/ollama.service.d/keep-alive.conf
sudo systemctl daemon-reload
sudo systemctl restart ollama
# warm the model:
curl -s -X POST http://localhost:11434/api/generate \
  -d '{"model":"qwen3.5-optimized:latest","prompt":"ok","keep_alive":-1}'
```

After the warmup, `ollama ps` shows `UNTIL: 24 hours from now` (vs `Stopping...` previously).
