---
name: launchpad-demo-seed-of-the-boards
description: "launchpad boards are seeded by occ launchpad:demo:load (PR #1564); a default-group dashboard hides the first-visit page, tile colours must be hex, dashboard URLs are by slug"
metadata:
  node_type: memory
  type: project
  hub: hub_programmes
  originSessionId: f8924ac5-b8db-4ba0-acb8-fa9ba5141373
  modified: 2026-11-22T18:59:21.849Z
  visibility: public
---

On 22 Nov 2026, launchpad PR #1564 added `occ launchpad:demo:load [--retire-showcases]`. The seed is data in `data/demo-seed/zuiddrecht-boards.json`, from design-system `screens-src/launchpad/DEMO-SEED.md`. It creates the demo users (password `[removed]`, documented in `docs/features/demo-seed.md`), the catalogue and the dashboards Vandaag, Mijn werkplek, Intranet Zuiddrecht, Team Vergunningen and Managementinformatie, each with a fixed UUID so it is idempotent. Widget types that are not registered yet fall back to another type or are skipped, so re-run the seed after new widgets land.

Traps found while building it:
1. A dashboard URL is `/apps/launchpad/<slug>`; the seeded slugs are `demo-<key>`. `/dashboards/<uuid>` falls back to the default dashboard.
2. Any `group_shared` dashboard in group `default` is visible to everyone. That covers the bundled showcases and the repair-step default "dashboard". While one exists, no user sees the first-visit page "U heeft nog geen dashboard" (board LpEersteKeer).
3. The launcher tile column `tile_background_color` is varchar(7), so it takes hex only. A CSS `var()` makes the insert fail.
4. Custom tiles need gridWidth >= 2, or gridstack staggers them. Label widgets 12 columns wide did not render; at 6 wide they do.
5. The getting-started tour is suppressed per user with the user pref `launchpad/pref_walkthrough_completed_version`.
6. The livepass stack (:8076, project livepass-launchpad) deploys with `~/sig-lanes/livepass/launchpad-work/deploy.sh`, which tars the tree into `custom_apps/launchpad`. Run every occ and Playwright command under `flock RUN.lock`.

**Why:** the lp-seed lane lost time on the hex column, the slug routes and an empty state that never appeared.
**How to apply:** to demo the first visit, use `--retire-showcases` and also remove the default "dashboard" on a throwaway instance. Re-run `launchpad:demo:load` after app-tile, wiki, work packages, my cases, pie chart or graph widgets merge.

Related: [[launchpad-start-page-lpvandaag-fits-one-screen]]
