---
name: a-bundle-over-budget-fails-the-release-run-so-no-unstable-build-ships
description: "When an app's webpack bundle creeps past its size budget on development, the Release workflow fails at the frontend build and no unstable release is published, so tenant pins and rehearsals silently miss every later merge (portaliq, 14 to 15 Oct 2026)"
metadata:
  type: reference
  node_type: memory
  hub: hub_release-and-branch-protection
  harvested_from: 47dfbae6-4ab7-4e69-8834-7d260b08c51c.md
  harvest_run: 2026-10-26-0903
  visibility: public
---

portaliq's `portaliq-site.js` has a 431 KiB budget enforced as an error (`hints: 'error'`). Gradual growth pushed development over it at #1574 (441,770 B against 441,344). From then on every Release run failed at "Install and build frontend" (`ERROR in asset size limit`), so there was no unstable release from 14 Oct 19:45 until the trim merged on 15 Oct. PR builds kept showing the red as "inherited from development", which hid that releases had stopped.

- Fix without raising the budget (portaliq #1589): `src/shared/i18n/en.json` mapped all 466 keys to themselves and cost about 27 KB; the translator already falls back to the key, so an empty English bundle changed no text. A spec now fails if en.json gets a value that differs from its key.
- nextcloud-vue: a successful release run can take 13 to 19 minutes before npm lists the version; wait before calling a release missing.

**How to apply:** before pinning or rehearsing, check the app's latest Release run succeeded after the merges you need (`gh run list --workflow release.yml`), and treat a red frontend build on development as a release blocker, not an inherited red.

Related: [[merging-nextcloud-vue-to-development-does-not-release-it]]
