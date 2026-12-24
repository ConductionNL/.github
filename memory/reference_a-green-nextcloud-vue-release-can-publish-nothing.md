---
name: a-green-nextcloud-vue-release-can-publish-nothing
description: "A nextcloud-vue release.yml run can end green, log 'published', push its git tag, and still leave the version absent from the npm registry (404, dev tag unmoved); a plain re-dispatch then releases nothing because the tag exists (8 Dec 2026, dev.74)."
metadata:
  type: reference
  node_type: memory
  hub: hub_release-and-branch-protection
  visibility: public
---

**Seen 8 Dec 2026:** nextcloud-vue `release.yml` run 48001331778 finished `completed/success`.
- Its log said "Release 2.312.0-dev.74 published on dev channel" (npm notice `+@conduction/nextcloud-vue@2.312.0-dev.74`), and it pushed the tag `v2.312.0-dev.74`.
- But `npm view @conduction/nextcloud-vue@2.312.0-dev.74` returned 404, and the `dev` dist-tag stayed on dev.73. npm accepted the publish and then lost it.
- A lane waiting for that change (#3266) would have waited for ever: the run was green.

**The fix:** a plain re-dispatch releases nothing, because the tag already exists and the workflow sees no new version. Instead, land a commit (an empty fix commit, nextcloud-vue #3267) and dispatch again, so the next number (dev.75) carries the change. Never pin the lost version.

**How to apply:** after any release a lane waits on, ask the authority. A green run is not proof. Run `npm view @conduction/nextcloud-vue dist-tags.dev` and `npm view @conduction/nextcloud-vue versions`, and compare the publish time with the merge time of the change you need. Related: [[the-instrument-answers-about-something-adjacent]] · [[nextcloud-vue-publishes-by-oidc-so-the-dead-npm-token-does-not-block-releases]]

**Not every missing version is lost (14 Dec 2026).** dev.130 (45.7 MB tarball) logged "published" at 08:58 and "Your package is being processed and may take a few minutes", but only reached the npm registry about 30-45 minutes later. Before calling a publish lost, check the publish step's log: an npm "being processed" line with "+ @conduction/nextcloud-vue@<v>" means it was accepted; wait up to an hour and check the registry JSON (`https://registry.npmjs.org/@conduction%2fnextcloud-vue`, `versions`) before republishing. A `[skip ci]` merge on development does NOT run the release at all; dispatch `release.yml` (workflow_dispatch) by hand.
