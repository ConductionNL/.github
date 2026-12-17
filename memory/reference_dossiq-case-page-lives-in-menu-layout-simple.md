---
name: dossiq-case-page-lives-in-menu-layout-simple
description: "The dossiq case page a user sees (tabs, side column, cards) is the simple-profile overlay in src/menu-layout.simple.json, not CaseDetail in src/manifest.json; edit there, and patch-replace keys only."
metadata:
  node_type: memory
  type: reference
  modified: 2026-11-04T22:10:00.000Z
  hub: hub_platform
  visibility: public
---

dossiq ships two structure profiles built from one manifest (`src/utils/structureProfile.js`). **`simple` is the default**, so live (:8080) and every board measure render `src/manifest.json`'s `CaseDetail` **through the overlay** `pages[id=CaseDetail]` in `src/menu-layout.simple.json` (~130 KB): `config` replaces keys, `configPatch.widgets` replaces the named top-level keys of a base widget (by id), `configAppend.widgets` adds the tab cards (`case-tasks-card`, `case-access-card`, ...), and `configPatch.widgets['case-panels'].content.tabs` is the tab strip the user sees (Overview, Files, Contact, Tasks, Case history, then More).

Cost me an hour on 4 Nov (lane DQB-B): the base manifest said `variant: focus` for tasks while live drew a table, because the overlay's `case-tasks-card` is what renders.

- A side card follows a tab by the tab's `id` (`tabs` / `notTabs`); a tab without `id` reports its first widget id, so give it one (`overview`, added in dossiq #5203).
- Neither file round-trips through `json.dump` (tabs, mixed inline objects): edit by anchored text inserts and confirm with `json.loads`; keep the edits as a replayable script, because `git checkout <file>` to undo one edit drops all the others.
- Guards: `tests/vitest/simpleCasePage.spec.js` pins the card lists; update it with the board name when a card is added.

Related: [[pages-are-manifest-config-over-abstract-widgets]]
