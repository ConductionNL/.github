---
name: a-shared-playwright-browser-cache-can-lose-the-browser-a-repo-pins
description: "The shared ~/.cache/ms-playwright on the box can lose the browser build a repo's Playwright pins when another session installs a newer Playwright, so that repo's e2e fails with 'executable doesn't exist'; use a private PLAYWRIGHT_BROWSERS_PATH and never touch the shared cache."
metadata:
  type: reference
  node_type: memory
  hub: hub_tests-e2e-playwright
  harvested_from: e7f5038b-4a0d-433d-b9dd-e4a887517d1d.md
  harvest_run: 2026-11-23-0900
  visibility: public
---

On 2026-10-14 the shared Playwright browser folder `~/.cache/ms-playwright` held only Chromium build 1243; nextcloud-vue's tests need chromium_headless_shell 1228, which had been removed, most likely by another session installing a newer Playwright.
Every nextcloud-vue e2e run then failed with "executable doesn't exist". That reads like a red test but says nothing about the code.
Library lane L7 worked around it with its own private copy of the right browser (`PLAYWRIGHT_BROWSERS_PATH=<lane dir>` plus `npx playwright install chromium` there); L6 did the same.
Seen again 13 Oct and later in the month: INT-NCV's full Playwright run (about 450 specs at 4 workers) uses its own PLAYWRIGHT_BROWSERS_PATH, stops its Vite harness (port 5299) by PID afterwards, and reruns a lone timeout failure at 2 workers before calling it flaky. Keep the fail-first control run so a green rerun still proves something.
**How to apply:** when an e2e run fails before any test with "executable doesn't exist", check which browser builds the shared cache holds against the version the repo pins. Install into a private `PLAYWRIGHT_BROWSERS_PATH` per lane; never delete from or reinstall into the shared cache, other sessions depend on it.

Related: [[pkill-by-name-kills-other-sessions-runs]] [[the-shared-dev-instance-is-cycled-by-other-sessions]]
