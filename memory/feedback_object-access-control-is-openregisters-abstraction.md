---
name: object-access-control-is-openregisters-abstraction
description: "Ruben, 19 Sep 2026: extra access control on an object (case access rules, classification clearance) is an OpenRegister abstraction that apps declare, not guard classes in the app"
metadata:
  type: feedback
  node_type: memory
  hub: working-style
  harvested_from: 726ab783-c245-417f-a019-4e0b46e189f6.md
  harvest_run: 2026-11-30-0900
  visibility: public
---

Given while answering the batched open questions; it led to the openregister#3969 specs `an-app-declares-object-access-rather-than-guarding-it` and `classification-clearance-on-an-object`.

dossiq's `CaseAccessPolicy`, `CaseAccessGuard` and `InformatieobjectAccessGuard` are therefore in the wrong repo. `CaseAccessPolicy` and `CaseAccessGuard` were one rule written twice with opposite fail postures, `CaseAccessPolicy` failed open on three branches, and filtering after the query made page counts and totals wrong.

**Why:** one access engine, one fail posture, and query-level filtering only OpenRegister can do.
**How to apply:** when an app needs per-object access rules, declare them as an OpenRegister authorization block or clearance, not a guard class in the app.

Related: [[object-actions-belong-in-openregister]]
