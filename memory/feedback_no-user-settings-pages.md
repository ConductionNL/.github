---
name: no-user-settings-pages
description: "Ruben 11 Oct 2026: apps ship NO Nextcloud personal settings pages (/settings/user/<app>); user config lives in the app's user settings modal, app config in the admin settings screen"
metadata:
  node_type: memory
  type: feedback
  originSessionId: e7f5038b-4a0d-433d-b9dd-e4a887517d1d
  modified: 2026-10-11T11:46:29.797Z
  hub: working-style
  visibility: public
---

Ruben (11 Oct 2026), on http://localhost:8080/settings/user/dossiq and /settings/user/decidiq: "WE DO NOT WANT USER configuration pages. User configurations goes into the user setting modal, application configuration goes into the admin configuration screen."

**Why:** two places to configure the same app confuse users; the in-app user settings modal is the one place for personal preferences, the admin screen for the app's configuration.

**How to apply:** no `<personal>`/`<personal-section>` in `appinfo/info.xml`, no `Settings\*Personal*` classes. Move each setting either into the app's user settings modal (personal preference) or into the admin settings (app-wide). Put this in every app build brief. On 11 Oct the apps that still had one: dossiq, decidiq (both being removed), launchpad, openregister, thematiq. Related: [[pages-are-manifest-config-over-abstract-widgets]].

Same day, layout rules from Ruben (dossiq Mijn werk screenshot): no inner scrollbars (navigation, header), one main scrollbar at the window edge, and grids span the full content width and shrink proportionally only when the right sidebar opens, never reserve its space before.

16 Oct 2026, extended to the boards: app configuration is on the Nextcloud admin page ONLY, also when a drawn board puts it in an in-app settings page (dossiq DqInstellingen asked; Ruben: "admin only", then "update the screens to move application config to the admin pages"). So the BOARDS get redrawn as the admin page (CnAdminSettingsShell board look, like LpBeheerAlgemeen); the app does not build an in-app settings page to match a board. Record configuration (a case type, a project, a portal) is data and stays in-app; personal settings go in the user settings modal. Design lane DS-ADMIN does the redraw (audit in ~/memcap-work/screens/round6/DS-ADMIN/audit.tsv).

- 2026-10-10 harvest (session 996cca68, screen review, one day before the rule above): Ruben said "persoonlijke instellingen zit altijd in de persoonlijke instelling modal van nextcloud", and later "geen enkele app heeft een board nodig voor persoonlijke instellingen, persoonlijke instellingen leven in een modal". design-system#165 redrew ten personal-settings boards from eight apps inside a dialog frame (the keepiq dialog, 720 wide, Nextcloud sections left, app section right); Ruben confirmed that frame. Note: dossiq#3530 (merged 2026-10-10, "Case types in my menu") put its picker in dossiq's Nextcloud personal settings section (`/settings/user/dossiq`, caption `href` in `/api/manifest`) before the 11 Oct rule, so it is one of the pages that has to move into the user settings modal.

- Ruben, 19 Oct 2026, correcting a margin-hunt plan that wanted to stop the "Mijn taken" card scrolling inside itself: "It's okay if the taken cards scrolls, its the margins that are wrong". A widget card may scroll its own rows; the no-inner-scrollbars rule is about navigation, header and the page, not about the content of a dashboard card. Don't cap rows or add "Alle taken" links to remove a card's scroll unless the board demands it.
