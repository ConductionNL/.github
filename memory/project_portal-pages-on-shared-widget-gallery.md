---
name: portal-pages-on-shared-widget-gallery
description: "7 Dec 2026 Ruben: portaliq site AND Mijn pages are edited on launchpad's grid with launchpad's widget gallery made shared in nextcloud-vue (CnWidgetPicker) and CnAddWidgetModal; edit mode opens in place from the buildiq button; a click selects, Add or a double click places."
metadata:
  type: project
  node_type: memory
  hub: hub_programmes
  visibility: public
---

**Ruben's decisions (7 Dec 2026, AskUserQuestion, twice):**
- **Both page models:** the public site pages (OpenRegister `page.body.widgets`) and the signed-in Mijn pages (`portalPage` blocks plus `portal.blockLayout`, until now without a grid or editor) move onto the shared grid.
- **Adding:** launchpad's gallery, made shared as `CnWidgetPicker` in nextcloud-vue. Click behaviour is **launchpad's**: a click selects, then "Widget toevoegen" or a double click places it at the first free spot; a drag places it at the drop.
- **Configuring:** nextcloud-vue `CnAddWidgetModal`. It replaces portaliq's `WidgetPalettePanel` and side inspector.
- **Entry:** the **buildiq button** in the header's utility row opens edit mode in place. This is consistent with [[layout-editing-lives-under-buildiq]].
- **Login-only widgets** show greyed in the gallery on public pages, with "Niet op een openbare pagina", rather than hidden.
- **Mijn pages** are edited by the portal's **page-editor groups**, not `adminGroups`.
- **Process:** spec and board first; build after approval.

**What existed before (do not rebuild it):**
- The grid (`CnDashboardGrid`) and in-place editing already ran in portaliq's site editor.
- The custom parts were the palette and inspector, portaliq's public widgets missing from the shared registry, and the Mijn pages.
- Visitors keep a GridStack-free CSS-grid bundle; custom portal domains cannot edit (REQ-PIE-009).

**Artifacts:**
- brief `~/memcap-work/portaliq-pagegrid/BRIEF.md`;
- spec PRs nextcloud-vue #3247 (shared-widget-gallery), launchpad #3770 (adopt), portaliq #3985 (pages-on-shared-widget-gallery, mijn-pages-on-grid);
- boards design-system #1434 (portaliq/PtSitePage, PtSiteEditMode, PtSiteWidgetGallery, PtSiteDragWidget, PtSiteConfigureWidget, PtSiteEditStates, kvk/PtHomeEdit).

Related: [[pages-are-manifest-config-over-abstract-widgets]] · [[portal-edit-programme]] · [[launchpad-thin-offload-2026-06-21]]

**ONE plan with widget-kit-1 (Ruben, 7 Dec 2026, decision on openregister sig-pipeline/state):**
- **The goal:** "all widget builders (launchpad, buildiq and portaliq) reuse the same modals and the same way of building a page" (WIDGET-KIT.md there).
- **apps-extra-1b's lane widget-kit-1 owns:** the picker in nextcloud-vue (#3246, aligned to spec #3247), `CnPageEditor`, `CnWidgetSettingsModal`, the shared dialogs, the one page JSON and the buildiq adoption.
- **Lane PG (apps-extra-74, a private routine) owns:** the launchpad and portaliq picker adoption, portaliq's public widgets in the shared registry, and the Mijn grid.
- 🔑 **Lease rule:** every nc-vue component and app change is leased on `sig-pipeline/state` (`leases/<lane>-<topic>.lease`) first. nc-vue merges and releases go as `MERGE PLEASE` and `RELEASE PLEASE` lines in its `COORDINATOR-QUEUE.md`.
