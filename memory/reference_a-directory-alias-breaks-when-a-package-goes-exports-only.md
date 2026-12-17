---
name: a-directory-alias-breaks-when-a-package-goes-exports-only
description: A webpack alias naming a package DIRECTORY or a file inside it breaks the day that package drops main/module for an exports map, and webpack blames the importing library instead of the alias.
metadata:
  type: reference
  node_type: memory
  hub: hub_patterns-ci-gates-and-tooling
  visibility: public
---

🔴🔥 **A WEBPACK ALIAS THAT NAMES A DIRECTORY, OR A FILE INSIDE A PACKAGE,
ENCODES AN ASSUMPTION ABOUT SOMEONE ELSE'S LAYOUT.** It holds until the package
publishes an `exports` map, and then it resolves to nothing.

Three instances in the fleet on 2026-09-08, all found the same afternoon:

| package | was | became |
| --- | --- | --- |
| `@nextcloud/axios` 2.6.0 | `main` + `dist/index.cjs` | no `main`, `exports` with only `types`/`import`, build at `dist/index.js` |
| `pinia` 4.0.3 | `main: index.js`, `module: dist/pinia.mjs` | NEITHER; `exports: {".": "./dist/pinia.js"}`, `type: module` |
| `@nextcloud/vue` 9 / `@nextcloud/dialogs` 7 | — | ESM-only, `exports` with a single `import` condition |

🔑 **THE ERROR NAMES THE WRONG FILE.** webpack reports the ISSUER of the
unresolvable import, not the alias that made it unresolvable. Both the axios and
the pinia failures read as

    Module not found: Can't resolve 'pinia' in
      node_modules/@conduction/nextcloud-vue/dist/esm/composables

so they look like a broken shared library, and every check that runs after the
install goes red at once. planninq and zaakafhandelapp both spent a diagnosis
on "what is wrong with nc-vue" before anyone read their own `resolve.alias`.

🔑 **The fix depends on which kind of alias it is.**
- Directory alias (`pinia$: node_modules/pinia`) → point at the concrete entry
  the `exports` map names.
- File alias (`@nextcloud/axios$: .../dist/index.cjs`) → usually DELETE it.
  Check first whether it was needed: if the shared library declares the package
  as a **peerDependency**, npm hoists exactly one copy and the bare specifier
  already resolves to it, so the alias was never doing the job its comment
  claimed.

⚠️ **A `$` alias fails LOUDLY AND WIDELY**, which is a feature — it takes every
consumer of the specifier down at once instead of half of them.

⚠️ **Check the app's `overrides` before adding a direct dependency.** filinq
pins `vite ^7.3.6` as a security override, and npm refuses a direct dep that
conflicts: *"Override for vite@^8.2.2 conflicts with direct dependency"*.
Raising the override to make an install succeed loosens a security pin to
accommodate a test-runner bump.

⚠️ **The same alias is not equally broken everywhere.** stackiq already pointed
its axios alias at `dist/index.js` and was fine; its pinia alias still failed
after the same fix that worked for launchpad, so read each app rather than
assuming the class implies the cure.
