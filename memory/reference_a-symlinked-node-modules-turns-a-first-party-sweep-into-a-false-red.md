---
name: a-symlinked-node-modules-turns-a-first-party-sweep-into-a-false-red
description: "In a clone whose node_modules is a symlink, rollup emits dependency chunks under an absolute-path mirror inside dist/esm, so a sweep that excludes only the dist/esm/node_modules/ prefix reports ajv and leaflet as first-party offenders."
metadata:
  node_type: memory
  type: reference
  originSessionId: d71d05d7-7669-4ca0-a605-ebc20ff2f143
  modified: 2026-09-19T16:13:32.075Z
  hub: hub_ci-local-verdicts
  visibility: public
---

In a nextcloud-vue clone at `~/memcap-work/ncv-form` whose `node_modules` was a symlink to the mounted checkout, the full jest run came back `1 failed, 780 passed`, and the failure was `tests/packaging/subpath-exports.spec.js` → "ships no CommonJS require call in any first-party dist/esm module", naming `dist/esm/nextcloud-docker-dev/workspace/server/apps-extra/nextcloud-vue/node_modules/ajv/dist/runtime/ucs2length.js`.

**Nothing was wrong with the change or the package.** With `preserveModules`, rollup writes each module under its path relative to the common root of all inputs. Resolving through a symlink makes a dependency's real path leave the package, the common root climbs to `/`, and every dependency chunk lands under `dist/esm/<absolute path mirror>/node_modules/...` instead of `dist/esm/node_modules/...`. The spec's first-party filter excludes exactly one prefix:

```js
name.startsWith('package/dist/esm/') && !name.startsWith('package/dist/esm/node_modules/')
```

so the mirrored copies pass the filter and get swept as first-party. The same suite is 781/781 where `node_modules` is a real directory, which is the control that separates the clone from the code.

🔑 **The tell is the offender's identity, not its path**: ajv, leaflet and w3c-keyname are nobody's first-party modules. Read *which* files a sweep names before believing the count.

🔑 **The robust predicate is `/node_modules/` anywhere in the path, not a prefix.** A prefix match assumes a layout the build only produces sometimes.

This is the false-RED mirror of [[a-symlinked-vendor-dir-tests-the-other-checkout]], where a symlinked `vendor/` made a worktree silently test the *other* checkout and both with-fix and without-fix ran green. Same cause, opposite symptom: a symlink moves where a tool thinks a file lives, and the tool answers confidently about the wrong tree either way. See also [[the-instrument-answers-about-something-adjacent]] and [[isolated-clone-build-wave-vendor-symlink-hazard]].

Measured 2026-09-19 on `fix/form-shows-the-server-reason`.
