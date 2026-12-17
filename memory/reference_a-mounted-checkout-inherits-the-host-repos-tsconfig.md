---
name: a-mounted-checkout-inherits-the-host-repos-tsconfig
description: "An app checkout mounted inside the Nextcloud server tree had no tsconfig of its own, so vite/oxc walked up into workspace/server/tsconfig.json, which extends an unresolvable @vue/tsconfig; every .ts spec died before collection while the run still printed \"1680 passed\"."
metadata:
  node_type: memory
  type: reference
  originSessionId: d71d05d7-7669-4ca0-a605-ebc20ff2f143
  modified: 2026-09-22T15:29:04.008Z
  hub: hub_tests-runs-that-never-ran
  visibility: public
---

buildiq ships `.ts` specs and depends on `typescript`, but owned **no tsconfig**. Vite's oxc transform resolves a tsconfig by walking UP from the file it compiles, so in a checkout mounted at `workspace/server/apps-extra/<app>` the walk reached `workspace/server/tsconfig.json`, which does `"extends": "@vue/tsconfig/tsconfig.json"` — a package in neither the app's `package.json` nor its lockfile.

```
 ❯ tests/vitest/shared-instance.spec.ts (0 test)
 FAIL  tests/vitest/shared-instance.spec.ts
      [TSCONFIG_ERROR] Failed to load tsconfig '@vue/tsconfig/tsconfig.json'
 Test Files  1 failed | 175 passed (176)
      Tests  1680 passed (1680)
```

**Ten assertions were dark and the summary said 1680 passed.** A suite that cannot be TRANSFORMED reports "1 failed | N passed" with **0 tests collected** — which scans like a failing test but is a file that never ran. Read the test COUNT, not just the file tally: 1680 → 1690 after the fix.

🔑 **It passed in a plain clone and on CI the whole time**, because neither has a parent tsconfig. The environment where the result is read was never the environment where the tests run, which is exactly what let it live. When a failure appears only in the mounted checkout, suspect the HOST TREE before suspecting the change — and conversely, a clone-only green proves nothing about a developer's box.

🔑 **The fix is for the repo to own its tsconfig** (conservative, `noEmit`, no `extends`, no new dependency), not to install the host's base or to patch the host tree.

🔑 **Write the guard in `.js`.** A `.ts` guard runs through the very pipeline it guards, so it goes dark with it. The guard asserts a root tsconfig exists and never extends a package the app does not depend on, plus a CONTROL that it is reading this app's own directory — mutation-checked: deleting the tsconfig reddens 2 of 3 while the control still passes.

Fixed in buildiq #903 (2026-09-22). **hermiq has the same shape** — 40 `.ts` files, no tsconfig — but its TypeScript is Playwright-only, so there is no reproduction yet; any app mounted under the server tree that adds vite/vitest TS specs inherits this.

Related: [[a-symlinked-node-modules-turns-a-first-party-sweep-into-a-false-red]] (the other "where the checkout lives changes the result" trap), [[a-symlinked-vendor-dir-tests-the-other-checkout]], [[hub_ci-lies]].
