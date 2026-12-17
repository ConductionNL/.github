---
name: nextcloud-core-css-beats-the-library-board-look
description: "Several Nextcloud core and thematiq rules silently beat the library's board-look CSS (id-weight border-box, nowrap tables, sidebar toggle, navigation scrollbar, placeholder opacity), each needing a specific counter-rule."
metadata:
  type: reference
  node_type: memory
  hub: hub_ui-layer-traps
  harvested_from: e7f5038b-4a0d-433d-b9dd-e4a887517d1d.md
  harvest_run: 2026-11-23-0900
  visibility: public
---

Found in the screens round, Oct 2026. Each was verified in computed styles on :8080:
- `server.css` has `#content[class*="app-"] * { box-sizing: border-box }` at id weight. The library's content-box rules for the table selection column (28px) and row-menu column (34px) lost, so the checkbox header clipped to a stray "[" and the 34px menu button overflowed the card. Fix (nc-vue #1499): `box-sizing: border-box !important` and widths that include padding (44px and 66px).
- Nextcloud's own stylesheet sets `table { white-space: nowrap }`, so a one-cell empty sentence ran wider than its section (dossiq #3929).
- `NcAppSidebar` draws a closed-state dock-right toggle (`.app-sidebar__toggle`) absolutely at the content's top right; on a board header it sits over the last button ("Meer" showed a stray square). nc-vue #1533 hides it under the board look and adds "Open sidebar" to the header menu.
- `NcAppNavigation` body has `overflow-y: scroll`, drawing an always-on track beside "Nieuwe zaak"; the list adds a second bar when the menu is tall.
- `CnDashboardPage` scrolls itself while the board look caps pages at 1240px, so the scrollbar sat inside the window with dead space to its right (nc-vue #1486: one scroller, flush with the window edge).
- thematiq nldesign `::placeholder { opacity: 1 !important }` defeats NcTextArea's hidden placeholder, so the floating label overlapped it (nc-vue #1606, thematiq #1323).
- 23-24 Oct 2026: server.css draws every `dt` as a 130px right-aligned inline block and gives `dl` 12px top padding; core sets `select { width: auto }`; thematiq's tertiary-button scope makes every tertiary NcButton primary blue when `primary_drives_components` is off; in NC 34 `#app-navigation-vue` is the inner nav; NcAppSettingsSection indents headings 12px. Prefer setting the token on the element over raising selector weight.
**How to apply:** when a board-look measurement is a few px off (a 4px, 13px or 28px constant), read the winning rule in DevTools before changing component code; the cause is usually a core or theme rule with higher weight.

Related: [[thematiq-link-and-widget-rules-beat-component-styles]]
