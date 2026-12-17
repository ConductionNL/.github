---
name: ncvue-published-dist-vue-runtime-bug
description: procest built against PUBLISHED @conduction/nextcloud-vue dist crashes at runtime (Vue defineComponent undefined); LOCAL_LIB source build works
metadata:
  node_type: memory
  type: reference
  originSessionId: 6f0e84a1-f836-4222-bfb5-6bf24a251a75
  modified: 2026-07-24T15:19:03.543Z
  hub: hub_build-deps-e2e
  visibility: public
---

Building procest with `USE_LOCAL_LIB=false` (consuming the **published** `@conduction/nextcloud-vue@2.0.2` rollup `dist/`) produces a bundle that **crashes at runtime**: `TypeError: Cannot read properties of undefined (reading 'defineComponent')` in `procest-shared-nc-vue.js`, blank app. The **`LOCAL_LIB_PATH=…/nextcloud-vue-vue3/src` build (procest webpack compiles the lib `.vue` source itself) works perfectly** — same procest source, same Vue 3. So the fault is in the lib's **rollup-built dist**, not procest and not the app source.

**Caught it the hard way (2026-07-23, deploying the flow builder to 8080):** I string-`grep`ed the `USE_LOCAL_LIB=false` bundle ("flow builder is in it ✓") and called it verified — classic [[manifest-widgetkey-phantom-and-renderer-bypass]] "grep is THEATRE" trap. It only surfaced when the page actually **ran** on 8080. **RUN the bundle, don't grep it.**

**Consequences:**
- Do **NOT** bump procest `development`'s `@conduction/nextcloud-vue` dep to `^2.0.2` until the dist is fixed — CI does `npm ci && build` against the published dist → broken app. (Left it at `^2.0.1` on the 8080 checkout.)
- To ship the flow builder to 8080 I deployed a **LOCAL_LIB (source-bundled) build** — larger, but runs.

**Likely root cause of the 2.0.2 CRASH (unconfirmed):** rollup `external`/interop for `vue` emitting a dist that resolves `vue` → undefined in a consumer's webpack. Related build-deps trap: rollup-plugin-vue + sass were undeclared devDeps → commit `622e1734` declared them.

## 🔥🔥 ROOT CAUSE CONFIRMED at 2.0.5 (2026-07-24) — different symptom, same "don't consume the dist" verdict → nc-vue **issue #532**

By 2.0.5 the dist no longer *crashes* — it **silently drops components**. The compiled **vue3 render** references every child by RUNTIME NAME while the script chunk registers NONE:

```
dist/esm/components/CnActionsBar/CnActionsBar.vue3.js
  const _component_CnOpenBuildEditButton = resolveComponent("CnOpenBuildEditButton")   # 19 such calls: NcActions, NcButton, CnIcon, MDI icons…
grep -o "CnOpenBuildEditButton" .../CnActionsBar.vue2.js | wc -l   # -> 0  (no components:{} registration)
```

The wrapper *does* statically import the module, but the render never uses that binding — so unless the CONSUMER globally registered those exact names, Vue resolves nothing and renders nothing. Building from **`src`** works because the app's own vue-loader emits proper local registration.

**Observed:** procest rebuilt vs published 2.0.5 with `USE_LOCAL_LIB=false` → "compiled successfully", 0 errors, but `cn-openbuild-edit__glyph` was **absent from the whole bundle** (button would just not render). Same build with `LOCAL_LIB_PATH=<vue3 worktree>/src` → button present, correct glyph, **0 console errors live on 8080**. ⇒ invisible to a compile check; only RUNNING (or scanning for the component marker) catches it. Affects ALL dist components, not just this button. Until #532 is fixed, leaf apps MUST keep building against the lib `src`.

See also [[procest-vue3-live-build-recipe-and-cnapproot-compat-crash]].
