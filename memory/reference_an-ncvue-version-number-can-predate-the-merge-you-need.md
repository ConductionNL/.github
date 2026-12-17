---
name: an-ncvue-version-number-can-predate-the-merge-you-need
description: "The next nextcloud-vue version number is not proof it contains your PR: 2.63.0 was published three hours before #1337 merged, and the release with it was 2.64.0; also npm lists a new version minutes before its tarball downloads (404)"
metadata:
  type: reference
  node_type: memory
  hub: hub_build-deps-e2e
  harvested_from: ca5e2c1c-6848-4df9-bfac-623f5ead0d87.md
  visibility: public
---

2026-10-06: after merging nextcloud-vue#1337 (22:41 UTC) and promoting development to beta to main, I told the dossiq lane to move to ^2.63.0. 2.63.0 had been published at 19:31 UTC from another session's work; the installed package had no bars variant, still kebab-cased slugs and an older bundled schema. The Release run on main published **2.64.0** at 22:46, which held #1337.

Second trap, 2026-10-07: the release run for 2.67.0 finished at 09:17, `npm view @conduction/nextcloud-vue@2.67.0` answered from 09:28, but `registry.npmjs.org/@conduction/nextcloud-vue/-/nextcloud-vue-2.67.0.tgz` and `npm pack` returned 404 for several minutes more while 2.66.0 downloaded fine. Lanes that bumped package.json first were left with an empty node_modules entry.

**How to apply:**
- read the version from the Release run log on main ("Published release X") or compare `npm view <pkg> time` with the merge time; do not assume "last version + 1";
- before a lane installs, check the tarball itself answers 200 (`curl -sI <tarball url>`), not only `npm view`;
- once installed, confirm `node_modules/@conduction/nextcloud-vue/package.json` version and that a symbol from your PR is in it.

Related: [[ncvue-app-lib-resolution-and-beta-publish]] [[stale-node-modules-green-build-broken-app]]
