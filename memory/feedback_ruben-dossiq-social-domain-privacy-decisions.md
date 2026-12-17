---
name: ruben-dossiq-social-domain-privacy-decisions
description: "Ruben's Oct 2026 privacy rules for dossiq's social domain: other-domain cases show only existence, domain and contact after a chosen legal ground and are logged; households and sensitive answers stay restricted to the sensitive group, administrators included."
metadata:
  type: feedback
  node_type: memory
  hub: working-style
  harvested_from: e7f5038b-4a0d-433d-b9dd-e4a887517d1d.md
  harvest_run: 2026-11-23-0900
  visibility: public
---

Rulings (21-24 Oct 2026) on the DqSociaalDomein household card and the move of Participatiewet, Wmo and Jeugdwet onto case types:
- Same domain: the reader's own social-domain cases show in full.
- Other domains: rows appear only after "Opzoeken in andere domeinen" plus a chosen legal ground, and show only that a case exists, its domain and the contact; each lookup is logged. Ruben confirmed 24 Oct that this existence check may look at open cases without checking whether the asker may open them (else a Wmo consultant is told "no case" when a confidential Participatiewet case exists).
- Households stay closed to administrators who are not in the sensitive group; the code comment was corrected to match and a test refuses such an admin.
- BSN and income/equity answers stay readable only by `dossiq-sensitive`: the case got its own BSN field and case-type fields can be marked sensitive (stored apart, same restriction). Flow guards may require a sensitive answer without showing it.
- "Who read the case" events are visible only to configured groups plus admins, enforced in OpenRegister (#4810).
- 18-19 Oct 2026: after an access audit (twelve admin-page schemas with no `authorization` block, readable by all staff), #4091 closed supplierUser, tenantBillingEvent, tenantUser/tenantMandate and avgIncident, and Ruben approved two groups: `dossiq-privacy` (breach incidents) and `dossiq-sociaal-domein` (indicatiestelling, mdoOverleg, reIntegratieTraject; dossiq #4096). Then still open for his decision: fieldEvidence, syncQueue/conflictRecord, wmsLayer.
**Why:** moving procedure data onto generic case-type answers would otherwise widen access to the whole team; privacy decisions are Ruben's, not a lane's.
**How to apply:** any lane touching social-domain data keeps access exactly as it was and adds a test that a team member outside the sensitive group sees nothing more; a new widening goes to Ruben.

Related: [[procedures-are-configuration-code-is-generic]] [[or-rbac-and-multitenancy-intent-2026-01]] [[security-fix-commit-messages-in-public-repos-must-be-neutral]]
