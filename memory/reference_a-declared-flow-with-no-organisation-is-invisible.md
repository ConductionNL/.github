---
name: a-declared-flow-with-no-organisation-is-invisible
description: "An x-openregister-flows declaration imports with organisation NULL, and every flow read is organisation-scoped — so the flow exists in the table and is returned by nothing, and can never be adopted"
metadata:
  type: reference
  node_type: memory
  hub: hub_patterns-openregister-and-ui
  visibility: public
---

Measured 2026-08-28 on a clean instance, running the case-flow e2e for the first
time (openregister#3005).

A flow declared through `x-openregister-flows` imported correctly — 18 nodes,
`enabled=false`, `owner=NULL`, exactly as `SchemaFlowImportListener` intends —
and was **absent from `/api/flows`**.

```
$ psql -c "select name, organisation from oc_openregister_flows"
Case behandeling                      |                                       <- ours
Gemeente Example — GitHub publisher   | 2293718d-117d-4df7-990f-2ca473b79bf9
Reisbureau Example — GitLab discovery | 2293718d-117d-4df7-990f-2ca473b79bf9
```

🔴 **Every flow READ is organisation-scoped.** `FlowService::findAll()` resolves
the active organisation and returns `[]` outright when it cannot — "no
resolvable tenant means no flows, never every tenant's flows". The importer
never set `organisation`, so the row matched no tenant and was returned by
nothing: not listed, therefore not openable, therefore **never adoptable**.

🔑 **The tell is a flow that is provably in the table and missing from the API.**
`FlowMapper::findAllFlows()` (unscoped, called directly) showed 3 flows; the
endpoint showed 2. Comparing those two counts is the cheapest diagnosis.

🔑 **It looks exactly like "the import failed"**, which is what sent me to the
importer first. The import had worked perfectly.

✅ Fix: the importer stamps the active organisation on creation. Resolved through
the container and null-tolerant, so a declared flow still imports where
OrganisationService is absent — it just stays unlisted, and now logs a warning
saying so.

⚠️ This was PRE-EXISTING and unnoticed because nothing had ever shipped a flow
declaration before. The two example flows are seeded through a different path
that sets the tenant. A defect reachable only by the first user of a feature is
invisible to every test that does not use it.

Related: [[a-shipped-step-dated-before-its-users-reaches-nobody]] ·
[[a-class-that-exists-is-not-a-class-that-runs]]
