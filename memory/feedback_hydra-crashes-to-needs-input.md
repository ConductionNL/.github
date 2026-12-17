---
name: hydra-crashes-to-needs-input
description: Hydra pipeline design rule — when a review/build container exits non-zero without a verdict, escalate to needs-input rather than retrying; visibility over silent recovery
originSessionId: cc86d019-0937-49f8-9fec-36eab955e279
metadata:
  type: feedback
  node_type: memory
  hub: hub_platform
  visibility: public
---
Container crashes in the Hydra pipeline (review/build containers exiting non-zero without emitting a verdict label) should land on `needs-input`, not trigger an automatic retry or fallback. Pair with the no-loop architecture: review fail → needs-input, review pass → done.

**Why:** Auto-retry masks the underlying cause (OOM, auth failure, rate limit, MCP hang, persona crash). The user explicitly wants crashes surfaced so they can investigate what actually broke. Silent retries waste quota and hide bugs.

**How to apply:** When touching `hydra-supervisor.sh` or review/build dispatch code, never add "retry once on crash" logic. If a container exits non-zero without a verdict, the existing fail-fallback (sets `*-review:fail`) is correct behavior — it routes through the normal no-loop path to `needs-input`. When diagnosing `needs-input` issues, check `logs/reviews/*.jsonl` and container exit logs first to distinguish "container crashed" from "reviewer voted fail".
