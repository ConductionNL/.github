---
name: cli-detection
description: Avoid deprecated Nextcloud \OC::$CLI accessor — use PHP_SAPI === 'cli' instead
metadata:
  type: feedback
  node_type: memory
  hub: hub_platform
  visibility: public
---

Use `PHP_SAPI === 'cli'` instead of `\OC::$CLI === true` for detecting CLI context.

**Why:** Nextcloud is deprecating `\OC::*` static accessors. `PHP_SAPI` is a pure PHP constant with no framework dependency — future-proof and used by Nextcloud core itself.

**How to apply:** Any time code needs to detect CLI context (repair steps, cron, occ commands), use `PHP_SAPI === 'cli'`. This applies to RBAC bypasses, multitenancy checks, and any other context-aware logic.
