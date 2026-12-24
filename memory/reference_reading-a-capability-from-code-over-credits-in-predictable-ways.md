---
name: reading-a-capability-from-code-over-credits-in-predictable-ways
description: "Rating our own capability column from code over-credits and under-credits in known ways (declarations, stale docblocks, headless cross-app DI, request-only specs, computed-but-undisplayed); checks for every reader brief"
metadata:
  type: reference
  node_type: memory
  hub: hub_patterns-research-and-reasoning
  harvested_from: 726ab783-c245-417f-a019-4e0b46e189f6.md
  harvest_run: 2026-11-30-0900
  visibility: public
---

Collected from the fleet parity readers, 25-26 Sep 2026:
- A declaration is not behaviour; in this schema-declarative fleet it is the dominant over-credit (shillinq had 124 unregistered lifecycle `requires` tags that make transitions abort).
- Stale docblocks mislead both ways (portaliq SessionController called the DigiD broker "dormant" while generic OIDC worked; humaniq's `docudesk` strings were docblocks). Grep with comments excluded.
- A route with no frontend caller may be reached headlessly by cross-app DI (dossiq calls filinq `DocumentService::generateDocument()`); grep sibling repos for `OCA\<App>`.
- A Playwright spec using only the `request` fixture never proves a page reaches anything.
- Computed but never displayed is its own class (larpinq's stat engine).
- One product-wide blocker (zaakafhandelapp ships no register) gets one row rated `no` plus a caveat, not a downrate of every row.
- Search by schema, not file name (humaniq EmployeeCompetence lives in `hr-agenda.json`).
- Rows drawn only from our own code cannot find a gap (pipelinq first pass: 191 yes of 196). Docs readings flatter the product (driving ILIAS overturned four docs-based guesses).

**How to apply:** put these checks in every reader brief; most are in the hydra parity skills (hydra#697-#708).

Related: [[routable-is-not-reachable]], a private note
