---
name: hydra-gates-releases-lag-its-main
description: "Apps run gates from the composer package, not from .github main, so a fix merged to main changes nothing until a tag is cut, and gates fail fleet-wide meanwhile."
metadata:
  node_type: memory
  type: reference
  originSessionId: 24a9e268-e1c2-4c5d-90e6-ac14b5b127bc
  modified: 2026-08-30T21:23:34.042Z
  hub: hub_ci-stale-world
  visibility: public
---

`conduction/hydra-gates` is consumed as a **composer package**, so every app's
gates run the last TAGGED release, never `.github` `main`.

Measured 2026-08-30:

- `v1.10.0` tagged **2026-08-27 18:18**
- the vendored manifest schema refresh 2.25.0 → 2.26.0 landed **22:35 the same
  day**, four hours later (commit `cae16763`, PR #602)
- **51 commits on `main` since the tag, 21 touching `hydra-gates/`**

Consequence: decidiq's `FlowDetail` page uses `type: "flow"`, which exists in
manifest schema 2.26.0 and not in 2.25.0, so **gate-22 (manifest-validation) and
gate-53 (effective-manifest-crossref) fail on every branch of every app using
that page type** — including `development`. The app's own
`npm run check:manifest` passes, because it validates against
`node_modules/@conduction/nextcloud-vue` 2.26.0.

🔑 **The gate PREFERS its own vendored schema on purpose** (`check_manifest.js`:
"pinned-first meant PASS certified against whatever schema generation the app
happened to have"). So there is no local override, and pointing the gate at the
app's copy would weaken its stated contract. **Cutting a release is the only
fix.**

⚠️ **But a release is not free.** The unreleased backlog turns on FOUR NEW GATES
at once — 99 manifest-l10n-coverage, 100 setup-demo-data-first,
102 demo-data-coverage, 103 locale-bundle-copy — across all 21 apps. See
[[a-new-full-tree-gate-reddens-every-branch-cut-before-the-fix]].

**Ruben's call 2026-08-30: do NOT cut it; he decides when.** Until then, gates
22 and 53 red on decidiq is expected and blocks nothing new.
