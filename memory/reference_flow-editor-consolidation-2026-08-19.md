---
name: flow-editor-consolidation-2026-08-19
description: "Flow editor consolidation shipped to development — state, transition shims, and the five traps it surfaced"
metadata:
  node_type: memory
  type: project
  originSessionId: 400eff6d-53e0-4564-a884-e6c802dfeba6
  modified: 2026-08-18T23:08:33.700Z
  hub: hub_build-deps-e2e
  visibility: public
---

**Flow-editor consolidation merged to `development` 2026-08-19** (nc-vue #675+#679, openregister #2553, openconnector #1286, openbuild #253, hydra ADR-096 #595). One shared editor: toolbar (Save/Run/Check/arrange/zoom), seeded `openregister.trigger-manual` start node on `/flows/new`, tabbed sidebar with role-aware searchable palette, dialect-safe `canvasEdges`, `catalogLoading` fix. Follow-up plan = nc-vue `openspec/changes/flow-editor-fleet-completion/` (beta release → lockfile bumps → shim removal → hermiq parity port; hermiq stays on its bespoke 7k-line builder until parity).

**Why:** the fleet ran three different flow editors over one backend, and "New flow" rendered an empty-state page that looked like a different product.

**How to apply:**
- **Transition shims are live in the apps** (marked "Transition wiring"): New-flow button in CnIndexPage `#actions` (2.3.x renders it; `#header-actions` only from 2.4), FlowDetailSidebar keeps save/run handlers, e2e feature-detects `NEW_EDITOR` by grepping the installed lib source for `cn-flow-detail__toolbar` (a version string can't tell npm 2.3.x from a synced pre-release tree). Remove after the lockfile bump.
- **nc-vue publishes ONLY from `main`+`beta`** (`release.yml` + `.releaserc.json`); a development merge ships nothing to npm, and every app's CI installs from npm — so app code that requires unreleased lib features WILL fail CI and break development at runtime. Dual-compat or wait.
- **Documented-but-unimplemented slot**: CnIndexPage's `#header-actions` was in the SFC docblock AND the docs page but no `<slot>` existed — hermiq's "New flow" button shipped into the void for months while the page looked fine. When a consumer's slot content doesn't render, grep for the actual `<slot name=` before trusting the docs. [[a-write-tool-that-cannot-read-its-own-output]]
- **nc-vue `npm run build` now cleans dist first** — before this, `rollup -c` accumulated dead files and the tarball shipped five Vue-2-era packages, which is what the packaging licence sweep's "not installed — licence unverifiable" really meant.
