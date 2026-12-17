---
name: ollama-qwen-setup
description: Local LLM configuration — Qwen 3.5 on Ollama with GPU optimizations for RTX 3070 Laptop 8GB
metadata:
  type: reference
  node_type: memory
  hub: hub_patterns-research-and-reasoning
  visibility: public
---

## Hardware
- RTX 3070 Laptop 8GB VRAM, Ryzen 7 5800H, 32GB RAM

## Ollama Setup
- Version: 0.17.6, port 11434
- Service: `/etc/systemd/system/ollama.service`
- Optimizations in service file:
  - `OLLAMA_FLASH_ATTENTION=1`
  - `OLLAMA_KV_CACHE_TYPE=q4_0`
  - `OLLAMA_NUM_PARALLEL=1`
  - `OLLAMA_MAX_LOADED_MODELS=1`
  - `OLLAMA_GPU_OVERHEAD=0`

## Models
- **`qwen3.5-optimized`** — primary model, 9.7B Q4_K_M, 16K context, 100% GPU, custom Modelfile with `num_ctx 16384` and `num_gpu 99`
- **`qwen3.5:latest`** — base model, 6.6GB disk
- **`qwen3:8b`** — fallback, older gen

## Performance
- `think: false` (via API): **43 t/s**, 2 tokens for simple responses
- `think: true`: **2.65 t/s**, ~150 tokens overhead — avoid for simple tasks
- Warm prompt eval: ~130 t/s

## API Usage
- OpenAI-compatible: `http://localhost:11434/v1/chat/completions`
- From Docker: `http://host.docker.internal:11434/v1/chat/completions`
- Use `think: false` for classification, summarization, translation tasks

## Hermes Agent
- Decided NOT to install — Claude already has skills, MCP, browser pool
- Architecture chosen: Claude → n8n → Qwen (no Hermes layer)
