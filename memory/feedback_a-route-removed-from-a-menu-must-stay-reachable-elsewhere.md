---
name: a-route-removed-from-a-menu-must-stay-reachable-elsewhere
description: "Ruben, 2026-10-06: when a simplified menu or redesign drops an entry, that functionality must stay reachable through another route; every lane names where each removed entry went"
metadata:
  type: feedback
  node_type: memory
  hub: working-style
  harvested_from: ca5e2c1c-6848-4df9-bfac-623f5ead0d87.md
  visibility: public
---

Ruben, while asking for the pixel-perfect Zuiddrecht build: "Lets make sure that if we remove a route to a certain functionality it stays available trough other routes."

How it was applied in October 2026 and what worked as proof:
- the simple menu profiles (dossiq, pipelinq, decidiq, learniq) keep every page; hidden modules got a "Modules en meer" page of link cards, and a test asserts the full profile still equals plain buildManifest (same entries, same pages);
- launchpad's "start page without navigation panel" moves every panel entry into a Menu button, with a test that every entry seen with the panel is in the menu without it;
- a hidden page header's actions were moved (New Request to the nav primary action, Documentation to "Help and explanation") and the PR body lists where each went;
- the capability comparison left the app, but the app links to its new home on the website.

**Why:** simplifying menus is the goal, losing features is not; admins and power users still need every page.

**How to apply:** put "where did each removed entry go" in every brief and PR body, and back it with a route-no-loss test rather than a screenshot.

Related: [[zuiddrecht-pixel-programme]] [[the-drawn-boards-are-the-ui-canon]]

- 2026-11-23 harvest (session e7f5038b, 8 and 16-17 Oct 2026): the same rule holds inside a page. Ruben on 8 Oct: compare every page against its current functionality and make sure nothing is lost, though it may move to another page. On 16 Oct he decided pipelinq's Mijn werk keeps its current component until a configured replacement does everything the current page does; PR #2438 stayed draft through two rounds because its own old-to-new table still lost priority sorting, the stale badge, the coloured priority badge, overdue texts and currency formatting. Same treatment for portaliq #1536 (dropped a "at least one language" validation, field defaults and single-Save behaviour). Lanes kept sections users have today even where the board omits them ("Rondleiding" in shillinq and launchpad settings dialogs). **How to apply:** a PR that deletes an app component for configuration must carry an old-to-new function table; anything lost becomes a library gap and the PR stays draft. Likewise hold a correct PR as draft if merging it makes the page look worse than today, until the library fix lands.

**13-18 Oct 2026, board-look round: the rule covers every capability, not only routes ("nothing a user has today may be lost").** PRs that would drop something were held as drafts or sent back, and the missing piece was built in the library first ([[build-the-external-dependency-do-not-park]]). Cases: a "Documentatie" link in four decidiq headers (held until the library's Acties menu could carry it), portaliq's free logo URL (library reference field got a typed-URL option), decidiq's re-import and setup-wizard buttons on the version card (library option to draw it after the app's sections, rather than hiding it), sorting by date and followers in pipelinq report tables (restored through a "Sortering" select), the "Alle verkoopfacturen" card link inside a shillinq tab (library tab strip shows the open tab's link), and the old dossiq Werkbord's column capacity, block reasons and merged-column colours (built into the library board before the old board was retired). Where the board itself drops something users have (shillinq's per-tile invoice count, the buffer card no board draws), ask Ruben; he chose to keep the buffer card.
