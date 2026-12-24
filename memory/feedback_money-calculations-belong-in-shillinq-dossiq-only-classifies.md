---
name: money-calculations-belong-in-shillinq-dossiq-only-classifies
description: "Ruben, 30 Oct 2026 (decisions 261-262): case cost reporting per Iv3 taakveld and per zaaktype is calculated in Shillinq; dossiq only classifies case types by taakveld and links out"
metadata:
  type: feedback
  node_type: memory
  hub: working-style
  harvested_from: 726ab783-c245-417f-a019-4e0b46e189f6.md
  harvest_run: 2026-11-30-0900
  visibility: public
---

- dossiq #4804 withdrew dossiq's own cost report: `iv3TaskField` is picked from Shillinq's `BbvTaakveld` catalogue; dossiq exposes only the case, its caseType and that type's `iv3TaskField`; no cost fields, sums or Iv3 route; the reports page gets a link card to Shillinq.
- shillinq #2121 (REQ-IV3-010/011, REQ-BBV-013) and #2122 (REQ-IV3-012 "Zaakkosten per zaaktype", totals equal to the Iv3 case-cost total, never added to GL lasten). Board: a panel on ShOverheid; DqRapportages became a link card.
- Decision 258, same day: a subsidy settlement appends no case costs (dossiq #4800, per ADR-081).

**Why:** summing money inside a domain app duplicates the finance app's catalogue and ledger (ADR-107 already ordered the duplicate taakveld list deleted). When dossiq or humaniq is missing, the report names the missing app instead of showing zero.
**How to apply:** when a domain-app spec or board sums costs or fees, move the calculation to a Shillinq requirement and leave a classification field plus a link card.

Related: [[procedures-are-configuration-code-is-generic]]
