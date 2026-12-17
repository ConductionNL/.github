---
name: walkthrough-close-button
description: CnWalkthrough got a ✕ close button (merged to nc-vue beta); pipelinq delivery gated on nc-vue beta publish
metadata:
  node_type: memory
  type: project
  originSessionId: d0e12be3-3083-429a-94a5-f8d49e435a2c
  hub: hub_programmes
  visibility: public
---

CnWalkthrough (the manifest-driven onboarding tour) had no discoverable exit —
footer Skip only calls `next()` (advances one step); the only real exit was
backdrop-click/ESC. Added a top-right ✕ button that calls `complete()` (persists
seen-version so it won't auto-show again) + `closeLabel` prop.

**Merged:** nextcloud-vue PR #79 → `beta` (2026-07-03). pipelinq version bump
0.5.24→0.5.25 PR #322 → `development`.

**Follow-up (gated):** pipelinq builds its git-ignored `js/` in CI against the
*published* nc-vue beta, so the ✕ won't reach pipelinq (or other apps) until a
new nc-vue beta containing #79 is published — blocked by the stuck nc-vue beta
publish. Once published, bump pipelinq's `@conduction/nextcloud-vue` dep past
beta.144 (caret allows it) and rebuild. See [[procest-leaf-restructure-and-ncvue-publish-block]].

Local test path: `localStorage.removeItem('cn-walkthrough-seen:pipelinq')` + reload
re-triggers the tour. Seen-version lives in localStorage `cn-walkthrough-seen:<appId>`.
