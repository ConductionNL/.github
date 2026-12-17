---
name: playwright-in-a-git-worktree-with-symlinked-node-modules-needs-a-long-timeout
description: "nc-vue Playwright specs fail on the default timeout inside a git worktree whose node_modules is a symlink, because vite serves the icons one by one; run with --timeout=240000 --workers=1 and confirm with a control run."
metadata:
  type: reference
  node_type: memory
  hub: hub_tests-e2e-playwright
  harvested_from: e7f5038b-4a0d-433d-b9dd-e4a887517d1d.md
  harvest_run: 2026-11-23-0900
  visibility: public
---

Seen 24 Oct 2026 (nc-vue #1882, `e2e/narrow-object-table.e2e.js`). In a worktree the harness takes over 30 s to load, so every test times out; locally 5/5 pass with `--timeout=240000 --workers=1`. CI does not hit it. The same agent proved the fix was the cause by running with the fix removed (fails exactly as CI did: "underline" expected, "none" received).
**Why:** a timeout in a worktree is an environment artefact, not a regression.
**How to apply:** run local Playwright from a real checkout or raise the timeout; do not "fix" CSS for a worktree-only timeout.
