---
name: dossiq-admin-settings-sections-map-to-the-apps-that-already-own-the-data
description: "Where dossiq's admin-board settings really live, so no second store is created: integriq owns connections and DSO activity mapping, shillinq owns leges, OpenRegister owns the working calendar, thematiq/Nextcloud theming own Huisstijl, portaliq owns portal intro and CORS."
metadata:
  type: reference
  node_type: memory
  hub: evergreen-refs
  harvested_from: e7f5038b-4a0d-433d-b9dd-e4a887517d1d.md
  harvest_run: 2026-11-23-0900
  visibility: public
---

Surveyed 17-18 Oct 2026 by BLD-Dq-E.
- Koppelingen table: integriq register `integriq`, schema `app_connection`, filtered on dossiq; DSO activities: integriq `dso_activity_mapping` (activityName, caseTypes, isActive, samenloop), already read by DsoIntakeCasePayload; Leges: shillinq `FeeSchedule` (targetApp, typeValue, amount, legalBasis, validFrom/validTo, overlap guard in FeeScheduleService); Handhavingsstrategie: dossiq's own `lhsMatrix`.
- Werkdagen en feestdagen: OpenRegister register `flow-timers`, object `working-calendar` (default `nl-national`); the schema allows create/update/delete for `admin` only and the `/api/flow-timers/calendars/preview` endpoint is admin-only, so non-admins see weekdays and added days but no holidays. Editing it changes closing days for every app on the default calendar.
- Huisstijl: logo and organisation name are Nextcloud theming (`/apps/theming/ajax/uploadImage`, `updateStylesheet`), theme is thematiq; only "Naam van de app voor medewerkers" is a dossiq key (`staff_app_name`). "Tekst boven Mijn zaken" is dossiq `portal_intro_text`, passed by CitizenManifest as collection `intro` and rendered by portaliq#1640. CORS allowlist is a read-only pointer to portaliq/Nextcloud (decided by Ruben).
- AI-toezicht tab and assistant panel on DqZaakAssistent belong to hermiq (per-object oversight leaf), not dossiq.
**How to apply:** before adding a dossiq setting, check this list; extend the owner's object or read it, never copy it.

Related: [[a-measuring-stub-can-be-the-bug-you-chase]]
