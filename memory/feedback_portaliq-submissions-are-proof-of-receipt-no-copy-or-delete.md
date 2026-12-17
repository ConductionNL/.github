---
name: portaliq-submissions-are-proof-of-receipt-no-copy-or-delete
description: "Ruben, 3 Nov 2026: a portaliq submission (PtInzendingen) is a proof of receipt, so its row and bulk actions offer no 'Kopiëren' or 'Verwijderen'; submissions leave only through retention or archival rules."
metadata:
  type: feedback
  node_type: memory
  hub: working-style
  harvested_from: e7f5038b-4a0d-433d-b9dd-e4a887517d1d.md
  harvest_run: 2026-11-23-0900
  visibility: public
---

Ruben answered PT-MED's question (AskUserQuestion, 3 Nov 2026): PtInzendingen drops "Kopiëren" and "Verwijderen". Spec portaliq#1923 keeps only the board's four row actions, removes copy and delete from row menu and bulk selection, and has a scenario that they stay absent. Re-registering a submission is staff-only, checked first.
**Why:** a submission records what a resident sent and when; copying or deleting it breaks that record.
**How to apply:** never add copy, delete or bulk delete to submission lists in portaliq (or a portal that reuses them); removal goes through retention/archival. Access-rule specs like #1923 went to Ruben for a look before merging.

Related: [[portaliq-external-portal]]
