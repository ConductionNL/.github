---
name: wsl-memory-budget-browser-pool
description: "WSL memory budget (22GB of 32GB host), browser pool cut 7→2, and why memory exhaustion happens (concurrent Claude sessions × eager MCP pools)"
metadata:
  node_type: memory
  type: reference
  originSessionId: b9282326-e6b1-441f-be6e-18ecb9ba336a
  hub: evergreen-refs
  visibility: public
---

Host has 32GB RAM. `.wslconfig` (2026-06-12) sets `memory=22GB`, `swap=16GB`, `processors=14`, and `[experimental] autoMemoryReclaim=gradual` — the previous `memory=30GB` left Windows ~1GB free and the whole machine thrashed (10GB swap used).

**Root cause of WSL memory exhaustion was NOT a leak**: every concurrent Claude Code session eagerly spawns the full MCP pool from `.mcp.json`. With 7 browser servers + n8n-mcp per session and ~12 sessions open, that was ~9.5GB (78 playwright-mcp + 34 n8n-mcp + 40 chromium processes). VS Code server adds ~8GB (Volar tsserver ~2.6GB, fileWatcher ~1.6GB before watcherExclude).

Mitigations applied 2026-06-12:
- Browser pool reduced 7→2 (`browser-1`, `browser-2`) in project-root `.mcp.json` + mirrors `.claude/.mcp.json` + `.claude/configuration.json` + CLAUDE.md. Wider parallel testing → sub-agents run `npx playwright` directly.
- `.vscode/settings.json` watcherExclude for node_modules/vendor/js/dist.
- `.wslconfig` change needs `wsl --shutdown` to take effect.

Habits that matter: close stale Claude Code sessions/panes (each holds ~700MB–1GB incl. its MCP pool); reload the VS Code window when tsserver/fileWatcher balloon; drain swap after big cleanups (`sudo swapoff -a && sudo swapon -a`).
