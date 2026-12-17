---
name: a-library-that-bundles-what-it-declares-as-a-peer
description: nextcloud-vue both inlines and peer-declares dexie, dompurify and marked — the bundled copy wins, so consumers cannot patch it and any version bump breaks the app's boot.
metadata:
  type: reference
  node_type: memory
  hub: hub_quality-analysers-and-lint
  visibility: public
---

🔴🔥 **A LIBRARY THAT BUNDLES A PACKAGE IT ALSO DECLARES AS A `peerDependency` SHIPS TWO
COPIES, AND THE BUNDLED ONE WINS.**

Measured 2026-08-27 on the published `@conduction/nextcloud-vue` 2.20.1 tarball:

- `package.json` → `peerDependencies: {"dexie": "^4.0.8", "dompurify": ..., "marked": ...}`
- `dist/bundled-packages.json` (53 entries) ALSO lists `dexie`, `dompurify`, `marked`
- and the dist really contains `dist/esm/node_modules/dexie/dist/dexie.js`

Intersect the two lists — that intersection should always be EMPTY.

**It breaks the app's BOOT, not a test.** pipelinq#1431 (dependabot dexie 4.4.4→4.4.5):

    [boot gate] The Pipelinq Vue app did not mount. The bundle loaded but rendered nothing.
      pageerror: Two different versions of Dexie loaded in the same app: 4.4.5 and 4.4.4

The app's lockfile held exactly ONE dexie. The second was the library's inlined copy.
pipelinq#1455 (marked bump) failed identically — **one cause, two red PRs.**

🔑 **It works today only by COINCIDENCE:** `development` pinned 4.4.4, equal to the bundled
copy. Every dependabot bump of a bundled-and-peered package breaks every consuming app.

🔑 **`dompurify` makes it a security defect.** It is the XSS sanitizer. The consumer cannot
patch it — bump the app's dependency, `npm audit` goes GREEN, and the vulnerable inlined
copy keeps running. The security check reports success over a live vulnerability. Compare
[[a-check-that-reads-the-source-cannot-see-the-artifact]].

🔑 **Diagnosis recipe:** when a lockfile shows ONE copy but the runtime reports two, the
second is inlined in some dependency's dist. `tar -tzf <pkg>.tgz | grep <name>` on the
published tarball, and intersect `bundled-packages.json` with `peerDependencies`.

Never inline a package that must be a singleton — a DB layer, a sanitizer, anything holding
global state. Related: [[npm-peer-resolution-traps]],
[[merging-nextcloud-vue-to-development-does-not-release-it]].
