---
name: build-first-live-check-per-app-later
description: Ruben 10 Oct 2026 (decisions 139-140): build lanes only build and keep going past checkpoints; one live-pass agent per app after its queue is empty
metadata:
  type: feedback
  node_type: memory
  hub: hub_agent-orchestration
  visibility: public
---
Build lanes only build: unit/vitest tests per PR, no instances, no browser, no live Playwright/Newman. Live tasks stay unticked "(live pass, decision 139)". When an app's queue is empty, ONE live-pass agent runs all its live checks on a throwaway instance, fixes small defects and archives in one PR. Lanes do not hand back at a checkpoint: open the PR, read CI once, cut the next branch from that head and continue; hand back only at ~300k tokens, empty queue or blocked. Never end a turn to wait for a background check.

**Why:** asked "budget-wise, build all specs first and then visually check them?", Ruben chose build-first + per-app live pass and auto-continue. He had also noticed the tab showed 8 running agents where I claimed 12: four had ended their turn "waiting" on background checks and were idle.

**How to apply:** count running agents with ListAgents (status running), not my own launch list. Put these three rules in every lane brief. Related: [[push-to-development-regularly]], [[use-more-subagents-to-go-faster]], [[build-all-programme]].
