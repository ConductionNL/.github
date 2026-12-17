---
name: the-openregister-organisations-index-lists-only-the-users-own-organisations
description: "GET /api/organisations returns only the organisations the signed-in user belongs to, so a partner (someone else's organisation) never appears; /api/organisations/search lists all."
metadata:
  type: reference
  node_type: memory
  hub: or-gotchas
  harvested_from: e7f5038b-4a0d-433d-b9dd-e4a887517d1d.md
  harvest_run: 2026-11-23-0900
  visibility: public
---

27 Oct 2026, dossiq share dialog and case sharing tab: both read `/api/organisations` and kept type `partner`, so the "organisation" select was always empty. On :8080 the index gave pieter 2 organisations; `/api/organisations/search` gave all 9, including the partner "Omgevingsdienst Zuid-Holland Zuid".
- Fix dossiq `r26/share-dialog-partner-orgs` (helper `src/utils/partnerOrganisations.js`, search endpoint with `_limit` 100, filter to partners). `TenantOnboardingTab` also uses the index but lists tenants for an admin, so it was left alone.
**How to apply:** when a picker over organisations must include other tenants' organisations, use the search endpoint.
