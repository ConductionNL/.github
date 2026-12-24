---
name: default-playwright-workers-oversubscribe-this-box
description: "conduction-website's full Playwright suite went red with DIFFERENT tests each run under the local default worker count, all green in isolation; at --workers=2, CI's count, it was 273/273. WebKit cannot launch locally at all."
metadata:
  type: reference
  node_type: memory
  hub: hub_tests-e2e-playwright
  harvested_from: 20ca1ae1-6b26-43fa-a10c-3f008cdc3752.md
  visibility: public
---

2026-09-20..23: after a night of builds and sweeps, two full local runs failed (cookie-console game, drawer, space-invaders), each run naming different tests; every one passed alone (13/13 three times, 26/26). `--workers=2` gave 273 of 273. Earlier the same symptom made me tell Ruben that preset 3.44.1 broke six arcade games; the A/B (3.44.0 and 3.44.1 both 24/24 on an English-only build, the failing run was a two-locale build next to another session's webpack build, 2.2 min vs 53.8 s against 600 ms click timeouts) proved it was load. I had to retract.

WebKit: the `mobile-safari` project downloads, but the binary cannot start here (missing `libgtk-4.so.1` and friends, no passwordless sudo for `--with-deps`). CI installs `npx playwright install --with-deps chromium webkit` and runs it; read CI for Safari results.

**How to apply:** a failing set that changes between runs is contention until proven otherwise. Rerun the failures alone, then the suite at `--workers=2`. Before claiming a version or change broke something, run an A/B that differs in exactly that one variable on the same machine state.

Related: [[parallel-npm-builds-oom-kill-wsl]] [[jest-with-two-workers-oom-killed-the-docker-environment]] [[the-docusaurus-dev-server-serves-a-cached-static-file]]
