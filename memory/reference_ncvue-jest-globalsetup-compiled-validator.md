---
name: ncvue-jest-globalsetup-compiled-validator
description: "nc-vue tests/schemas failing for no reason = stale/missing gitignored validateManifestV2.compiled.js. Fixed by a jest globalSetup (ncvue#183) — but know the symptom, it wastes time."
metadata:
  node_type: memory
  type: reference
  originSessionId: 6852ba40-298d-42fe-93cf-b0cde416470d
  hub: hub_build-deps-e2e
  visibility: public
---

`src/utils/validateManifestV2.compiled.js` is **generated** from `src/schemas/app-manifest-v2.schema.json` by `scripts/build-validators.js`, and it is **gitignored**. So a fresh clone / new worktree has no copy, and a schema edit leaves a stale one.

`package.json` has a `pretest` hook — which covers `npm test` but **NOT `npx jest`, `jest --watch`, or an IDE runner**, all of which call jest directly and skip npm lifecycle scripts.

**The symptom is a red herring.** Either `tests/schemas/*` cannot resolve the module (the suite reports **0 tests** — easy to misread as "fine") or it validates against a stale schema and fails perfectly good cases (7 failures seen 2026-07-12). Both look like a regression in whatever you were actually working on. I chased this on a promotion merge before spotting it.

**Fixed** in ncvue **#183**: `jest.config.js` now has `globalSetup: '<rootDir>/tests/globalSetup.js'`, which rebuilds the validator when it is missing or older than the schema (and skips the work otherwise). If you are on an older checkout and see it: `node scripts/build-validators.js`.

Related: [[ncvue-standalone-validator-ajv-formats-crash]].
