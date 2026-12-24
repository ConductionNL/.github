---
name: launchpad-start-page-lpvandaag-fits-one-screen
description: "Ruben, 22 Oct 2026: the launchpad start page fills one screen with nothing below the fold, app tiles and one Meer menu; board launchpad/LpVandaag is drawn, launchpad #885 was still open on 4 Nov 2026"
metadata:
  type: project
  node_type: memory
  hub: hub_programmes
  harvested_from: 2c393fa6-b083-4fcb-9985-382f4ff4fbd2.md
  harvest_run: 2026-11-04-0855
  visibility: public
---

Ruben on `/apps/launchpad/dashboard`: full screen, no stuff below the fold, tiles for apps, no double menu items. Neither existing board fitted (LpStart and LpWerkplek both run below the fold), so a new one was drawn.

**Board:** `launchpad/LpVandaag` (design-system #592, merged 26 Oct 2026). Must fit 1440x900 and 1366x768 without page scroll; long widgets scroll inside their own card. Below phone width it stacks and the page may scroll. Gear, hamburger, ... and Delen merge into one "Meer" menu; the second Dashboards entry and the duplicate Beheerinstellingen go. Every existing action stays reachable, once, with the guard it had.

**State on 4 Nov 2026:**
- Merged: nc-vue #1959 (`CnDashboardGrid` `fillHeight`, `CnAppTilesWidget`, `CnGroupedMenu`, `CnHeaderWidget` `greetingLine`), promotion #1960 to beta, calendar toggle #1956.
- OPEN: launchpad #885, branch `feat/lpvandaag-board`. On 26 Oct it still pinned nc-vue `^2.90.0`, while launchpad development is now on `^2.171.0`; it needs development merged in. Its known reds then were inherited (gate-23, Security npm, Frontend format).

**To finish:** merge #885, `npm ci && npm run build` in the mounted launchpad checkout, then `occ launchpad:template:install mijn-werkdag --update --dry-run` and again without `--dry-run`. That moves the template from version 4 to 5 and every member's copy follows. No PHP migration or app version bump.

**Why:** the employee's landing page must show the working day at a glance, without two competing menus.
**How to apply:** check #885's state first; do not add below-the-fold content or a second menu to this page without a board change.

Related: [[launchpad-is-the-landing-page-not-the-nextcloud-dashboard]] [[the-drawn-boards-are-the-ui-canon]] [[zuiddrecht-pixel-programme]]
