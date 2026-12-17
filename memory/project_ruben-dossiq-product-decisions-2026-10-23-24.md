---
name: ruben-dossiq-product-decisions-2026-10-23-24
description: "Ruben's dossiq product rulings of 23-24 Oct 2026 (Catalogus removed, re-integratie as a saved view, social-domain procedures as case types with Awb 4:13 deadlines, VNG Woo retention, enforced rights table, finance in shillinq); the full log is R20/DECISIONS-FOR-RUBEN.md."
metadata:
  type: project
  node_type: memory
  hub: hub_programmes
  harvested_from: e7f5038b-4a0d-433d-b9dd-e4a887517d1d.md
  harvest_run: 2026-11-23-0900
  visibility: public
---

Ledger: `~/memcap-work/screens/round6/R20/DECISIONS-FOR-RUBEN.md` (asked one by one via AskUserQuestion on 24 Oct); plan `R20/PLAN-DOSSIQ-100.md`.
- Navigation: the Catalogus is removed; its items sit under Geavanceerd (Zaaktypen first, Attributen, Sjablonen, a new admin Objecttypen page); old links redirect; "Winkel" is Marktplaats.
- Re-integratie trajecten is a case type and a standard saved view on Cases like Woo-verzoeken (no own menu item). Participatiewet (Bijstandsaanvraag), Wmo and Jeugdwet are case types too; Bijstandsaanvraag and Melding Jeugdwet get an 8-week decision deadline on Awb 4:13 lid 2 (the Participatiewet itself has none).
- Woo retention follows the VNG Selectielijst: granted 5 years, refused or withdrawn 1 year, also for existing installs.
- Rights table: "own team" is a real rule evaluated at check time; a role can be limited to phases and outside them every edit stops (reads still allowed); "Besluiten" shows the mandate from the mandate register; documents get read/add/delete rights per role enforced on the files; a confidentiality level covers the lower levels; the table is enforced, not just shown.
- Finance: quotations, invoices, payment requests and payouts link to several objects (shillinq); one "Financial documents" card; dossiq's own payout records move to shillinq; a forfeited dwangsom raises a shillinq invoice via case-type config.
- Smaller: case types get a colour field (Woo red, Omgevingsvergunning teal, Melding amber); the board's 3 default views first, the rest under "Meer standaardweergaven"; Inplannen "Wanneer" prefills the next working day 10:00; investigation steps (Onderzoek) are a repeating protected case-type field; saved views get an icon, a hover description and a count pill.
**How to apply:** read the ledger before re-asking any of these; a UI-changing decision ships with a board PR.

Related: [[the-drawn-boards-are-the-ui-canon]] [[procedures-are-configuration-code-is-generic]] [[marketplace-not-store]]
