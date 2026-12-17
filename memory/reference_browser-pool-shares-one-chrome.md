---
name: browser-pool-shares-one-chrome
description: "The browser-2..7 Playwright MCP pool sessions share one Chrome here, so parallel sub-agent browsing races and contaminates page state"
metadata:
  node_type: memory
  type: reference
  originSessionId: 08f916aa-2a86-485b-94aa-4a9a28007b46
  hub: dev-environment
  visibility: public
---

The CLAUDE.md browser pool (`browser-1`..`browser-7`) is documented as "isolated" for parallel sub-agents, but in this environment sessions **browser-2..7 drive a single shared Chrome instance**. Launching multiple browser sub-agents in parallel (one per pool number) causes cross-talk: an agent on `browser-2` sees another agent's URL (`net::ERR_ABORTED` on navigate, the URL bar jumping to a sibling agent's page). Verified 2026-07-10 during a Shillinq smoke-test fan-out — 5 parallel sonnet agents contaminated each other and returned untrustworthy verdicts.

**How to apply:** For multi-page UI smoke sweeps, run **sequentially on `browser-1`**, or pair browsing with a **static audit** (parse the manifest/schema offline, then live-verify only the flagged cases via `browser_evaluate` + the OpenRegister objects API). Do not fan out page-load testing across the pool expecting isolation. `browser-6` (headed) is still fine for the single main agent when the user wants to watch.
