---
name: a-vendored-singleton-blanks-the-app-and-npm-ls-shows-one
description: "nc-vue vendors dexie INSIDE its dist; a version mismatch aborts boot and blanks the page, while npm ls reports exactly one copy and every CI check stays green"
metadata:
  node_type: memory
  type: reference
  originSessionId: 99ca41fe-61e1-4d33-8949-fc5289b47e34
  modified: 2026-08-21T10:20:00.000Z
  hub: hub_build-deps-e2e
  visibility: public
---

🔴🔥 **petstore's dashboard rendered a BLANK PAGE. Every check was green.**

```
Error: Two different versions of Dexie loaded in the same app: 4.4.5 and 4.4.4
```

Dexie aborts when loaded twice at different versions. It throws during boot, so
**no Vue component mounts** — the Nextcloud chrome renders and the app area is
empty, which reads as "app has no content", not as a crash.

**`@conduction/nextcloud-vue` VENDORS dexie inside its published dist:**
`dist/esm/node_modules/dexie/dist/dexie.js`.

🔑 **`npm ls dexie` reports exactly ONE copy.** The vendored file is not a
resolvable `node_modules` entry, so it is invisible to the dependency tree, to
`npm ls`, to `npm audit`, and to every gate. I chased it through the lockfile
twice before grepping `node_modules/@conduction/nextcloud-vue/dist/`.

**The trigger is TWO copies AND DIFFERENT versions.** Bumping nc-vue 2.3.0 →
2.9.2 moved petstore's own copy to 4.4.5 while the vendored one stayed 4.4.4.

⚠️ **`splitChunks` with `enforce: true` DEFEATS tree-shaking.** hrmq has the
same dexie 4.4.5 + nc-vue 2.9.2 and is fine — it has no splitChunks, so the
unused dependency is dropped. petstore's enforced vendor group forces it in.
Adding dexie to a shared cacheGroup does NOT fix it: splitChunks cannot dedupe
a copy already inlined in a dependency's dist.

**Fix: remove the unused direct dependency.** 15 fleet apps declare `dexie` and
**none import it in `src/`**. hermiq and pipelinq already ship TWO copies in
separate chunks and survive only because both are the same version.

Reported upstream: ConductionNL/nextcloud-vue#719 (a singleton that aborts on
double-load must be a PEER dependency, never inlined).

🔑 **A blank page with green CI means a runtime abort — open the console.**
No static check can see this.

Related: [[splitchunks-without-script-tags-breaks-boot]],
[[stale-node-modules-green-build-broken-app]], [[patterns]].
