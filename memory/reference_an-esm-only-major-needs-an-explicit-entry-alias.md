---
name: an-esm-only-major-needs-an-explicit-entry-alias
description: "A webpack directory alias stops resolving when a package goes ESM-only, and the error reads as a missing dependency"
metadata:
  node_type: memory
  type: reference
  originSessionId: 52d46130-550c-43fa-b074-2e9b98b8d718
  modified: 2026-08-21T05:47:07.650Z
  hub: hub_build-deps-e2e
  visibility: public
---

**A DIRECTORY ALIAS DIES WHEN A PACKAGE GOES ESM-ONLY, AND THE ERROR BLAMES THE WRONG THING.**

`@nextcloud/dialogs` 6 → 7 (hermiq, 2026-08-21). v7 declares:

```json
"type": "module",
"exports": { ".": { "types": "./dist/index.d.ts", "import": "./dist/index.mjs" } }
```

No `main`, no `module`, no `require`, no `default`. hermiq's `webpack.config.js` aliased it to a **directory**:

```js
'@nextcloud/dialogs': path.resolve(__dirname, 'node_modules/@nextcloud/dialogs'),
```

Fine while v6 had a `main` to find. Against v7 the alias points at a folder with no entry point → **18 copies of**:

```
Module not found: Error: Can't resolve '@nextcloud/dialogs' in '.../src/dialogs'
```

🔑 **THE MESSAGE IS ACTIVELY MISLEADING.** The package IS installed, at the right version, and `npm ci` exits 0. "Can't resolve" reads as a missing dependency, so the obvious next moves — reinstall, check the lockfile, check the version — all investigate the one thing that is not wrong. Check `jq '{type,main,module,exports}' node_modules/<pkg>/package.json` FIRST.

Fix: alias the explicit entry file, with `$` so subpath aliases still win.

```js
'@nextcloud/dialogs$': path.resolve(__dirname, 'node_modules/@nextcloud/dialogs/dist/index.mjs'),
```

⚠️ **The same config already carried the same fix for `@nextcloud/vue$` v9, with a comment explaining it** — four lines above. A repo that has already solved this once will hit it again on the next package that goes ESM-only; grep the config for `$` aliases before assuming the build is broken.

**A green build is not evidence the code shipped.** Confirm by grepping the BUILT output for the package's own runtime, not the exit code — here `toastify` and `toast-undo` in `js/hermiq-main.js`, `hermiq-companion.js`, `hermiq-agent-leaf.js`, `hermiq-shared-nc-vue.js`.

⚠️ **Check whether a dependency constraint MOVED OWNER rather than disappeared.** The config's `resolve.modules` note justified nested-first resolution because "dialogs is built against @vueuse/core <=12". v7 depends on `@vueuse/core ^14.3.0` and its dist references vueuse **zero** times — the constraint is now carried by `@conduction/nextcloud-vue`. The rule was still load-bearing; only the named package was wrong. Correct the note, do not delete the rule.

Related: [[stale-node-modules-green-build-broken-app]], [[splitchunks-without-script-tags-breaks-boot]]
