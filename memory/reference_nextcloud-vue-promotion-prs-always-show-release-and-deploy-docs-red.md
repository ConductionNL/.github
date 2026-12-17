---
name: nextcloud-vue-promotion-prs-always-show-release-and-deploy-docs-red
description: "nextcloud-vue development-to-beta and beta-to-main promotion PRs always fail 'Release' and 'Deploy Documentation' (the release runs on the push to main), and the npm version is set by semantic-release, so watch npm instead of predicting it."
metadata:
  type: reference
  node_type: memory
  hub: hub_release-and-branch-protection
  harvested_from: e7f5038b-4a0d-433d-b9dd-e4a887517d1d.md
  harvest_run: 2026-11-23-0900
  visibility: public
---

Observed across the 24t2l-24t2r releases, 27-29 Oct 2026.
- Promotion PRs (#1981, #1985, #1991) show "Release" and "Deploy Documentation" red every time; they merged fine and npm published on the push to main. Treat those two as expected; any OTHER red (e.g. CodeQL on #1989) needs reading.
- Merging a batch PR into nextcloud-vue development needs GitHub's own Playwright check green even with --admin; a beta-into-development sync PR needs its 3 required checks. Local Playwright under load (load 30-58) times out by the dozen and decides nothing.
- The published version is not predictable from the batch: 24t2k came out as 2.157.1 and 24t2n as 2.159.1 (patches), not the expected minors. Watch `npm view @conduction/nextcloud-vue version` and send the real number to the app integrators.
- design-system board PRs to main fail `branch-protection / check-branch`; it is not required there and they merge.

Related: [[a-promotion-conflicts-until-the-merge-base-moves]] [[ruben-authorised-npm-promotion-merges-and-purge]] [[release-promotions-merge-on-tree-identity]]
