---
name: every-app-entry-point-must-import-the-library-css-and-translations
description: "An app entry file (main or admin settings) that does not import @conduction/nextcloud-vue's stylesheet or register its translations renders unstyled or English, and can look fine only because another app's copy of the library CSS happens to be on the page."
metadata:
  type: reference
  node_type: memory
  hub: hub_patterns-openregister-and-ui
  harvested_from: e7f5038b-4a0d-433d-b9dd-e4a887517d1d.md
  harvest_run: 2026-11-23-0900
  visibility: public
---

14 Oct 2026: launchpad's main entry never imported the library stylesheet (pipelinq, dossiq and shillinq do). Its board look came only from other apps' copies on the page; once hermiq's old copy was removed, the Flows toolbar buttons sat centred. One-line fix, launchpad #861.
16-17 Oct 2026: the ADMIN entry files had the same gap. dossiq's admin page loaded none of the library CSS; pipelinq's admin page went from 59 library rules to about 6,200 after adding the import, shillinq from 23 (dossiq #3933, pipelinq #2496, shillinq #1996, larpinq #857, portaliq #1588).
Same week: 2.85.0 translated the admin shell through the library's own Dutch texts, but 5 of 6 apps never registered those translations on the admin page, so it read "Application name", "Up to date". Each app's bump PR added the call; library #1667 (2.88.0) then made the admin shell and version card call `ensureTranslations()` themselves.
- Exceptions: decidiq needs no import because the library injects its whole stylesheet from JavaScript (`<style data-cn-library>`, about 1.2 MB); portaliq's webpack drops that side effect, so it does need the import. Live check: `.cn-` rule count in the thousands via document.styleSheets.
- Without CnAppRoot the library's cnTranslate prints schema titles, so the admin entry must also provide cnTranslate with the app catalogue (pipelinq #2516 also translated the POS role cards).
**How to apply:** for every new entry point (main.js, admin settings, a leaf), import the library CSS and register translations, and check live that the page's computed styles come from this app's bundle. Adding the CSS can make a pixel score worse when sections become half-width cards; add `wide` on `CnSettingsSection` in the same PR.

Related: [[a-companion-that-injects-old-library-css-overrides-every-app]]
