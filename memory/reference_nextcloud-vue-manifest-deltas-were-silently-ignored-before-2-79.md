---
name: nextcloud-vue-manifest-deltas-were-silently-ignored-before-2-79
description: "Before nextcloud-vue 2.79.0 every app's manifest delta was silently dropped: the compiled validator required ajv runtime helpers that the consumer's webpack tree-shook away, it threw 'f is not a function', and useAppManifest swallowed that and kept the bundled manifest"
metadata:
  type: reference
  node_type: memory
  hub: hub_gates-defects-behind-green
  harvested_from: 996cca68-a7f2-4025-a6d0-7b37ec4d98fc.md
  harvest_run: 2026-10-26-0903
  visibility: public
---

Found 2026-10-10 on the :8098 review instance (dossiq menu caption pencil and `ct-` menu entries did not appear). Reproduced read-only in dossiq's live bundle:
- The compiled manifest validator called `require("ajv/dist/runtime/ucs2length").default` (and `equal`).
- The consuming app's webpack dropped those modules because nextcloud-vue's `sideEffects` allowlist does not cover them.
- Validation threw `f is not a function`; `useAppManifest` caught it silently and kept the bundled manifest. Every delta in every app was ignored, with no warning. All unit tests were green because they run the validator unbundled.

Fix: nextcloud-vue#1450 (released in 2.79.0) inlines the helpers, fails the build if any `require(` is left in the compiled validator, and makes `useAppManifest` warn when resolving throws.

**How to apply:** if a manifest delta or `/api/manifest` change does not show in an app, first check the app's installed nextcloud-vue is 2.79.0 or later. A library test that passes unbundled says nothing about the consumer's bundle; probe the built bundle.
