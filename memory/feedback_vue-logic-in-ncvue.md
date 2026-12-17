---
name: vue-logic-in-ncvue
description: "Vue/UI components and behavior should primarily live in @conduction/nextcloud-vue, not per-app. Fix bugs upstream in the library, not by duplicating components or styles in individual app repos."
metadata:
  node_type: memory
  type: feedback
  originSessionId: 72b50101-ddbe-4615-8d14-a7cac62a147b
  hub: hub_platform
  visibility: public
---

When a Vue component bug surfaces in a host app (openbuilt, decidesk, mydash, etc.), the fix belongs in `@conduction/nextcloud-vue`, not in the host app. Patching the bundled output in node_modules or in the host app's compiled JS is acceptable as a transient verification step but never the canonical fix.

**Why:** The library exists to centralize UI; per-app forks fragment behavior and force the same fix to be re-discovered in every consumer. The user explicitly reminded me of this on 2026-05-16 after I patched openbuilt's bundled JS to verify a CSRF/v-show fix that ultimately needed to land in nextcloud-vue.

**How to apply:**
- Component bugs / styling / event handling → fix in `nextcloud-vue/src/components/Cn*` and submit a PR to `beta` (per [[nextcloud-vue-uses-beta-branch]]).
- Composable bugs (useObjectStore, useAiChatStream, etc.) → same — fix in `nextcloud-vue/src/composables/`.
- Manifest renderer / `CnAppRoot` / `CnPageRenderer` quirks → same.
- Patches to `node_modules/@conduction/nextcloud-vue/dist/*` or to a host app's `js/*-main.js` are valid only for **runtime verification** (faster than rebuilding); always commit the canonical source change to nc-vue and surface the downstream rebuild as a follow-up.
- After landing the nc-vue fix, propagate via: bump `package.json` version on `beta` → publish → bump dep in each consumer → rebuild.
