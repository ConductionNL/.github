---
name: a-library-bump-pr-must-run-the-full-vitest-not-only-touched-specs
description: "A dossiq nextcloud-vue bump that ran only the touched specs merged green while an untouched node-environment spec started failing at load ('window is not defined')."
metadata:
  type: reference
  node_type: memory
  hub: hub_build-deps-e2e
  harvested_from: e7f5038b-4a0d-433d-b9dd-e4a887517d1d.md
  harvest_run: 2026-11-23-0900
  visibility: public
---

17 Oct 2026. After #4067 (^2.96.0), `tests/vitest/taskSearchFields.spec.js` failed at import: 2.96's `resolveFilterTokens` imports `@nextcloud/auth`, which needs `window` at import time, and the spec ran in the node environment. Fix: `// @vitest-environment jsdom` on the spec (PR #4071; full vitest 307 files / 3340 tests green).
**Why:** the bump PR's gate was "touched specs only", which cannot see a dependency change breaking an untouched file.
**How to apply:** every nextcloud-vue bump runs the full vitest once (INT-DQ does this on the bump commit alone before merging branches), plus check:manifest against the re-vendored schema.

Related: [[one-batch-per-round-component-first]]
