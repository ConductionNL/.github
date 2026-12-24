---
name: dedup-marker-drift-resolution-2026-07-05
description: "Cross-app dedup/#267 + procest#155 resolved as false-positives; real fix was x-schema-org marker drift; nc-vue publish healthy at beta.151"
metadata:
  node_type: memory
  type: project
  originSessionId: 60c0e9fd-e53c-4a8a-901a-108721315dfb
  hub: hub_programmes
  visibility: public
---

Resolution of the ADR-048 fleet-dedup follow-ups (2026-07-05). Recurring lesson: **audit-based "duplicate/stale-copy" premises kept collapsing on contact with the real data — always inspect the target before merging/deleting.** Links: [[cross-app-semantic-references-adr048]].

## nc-vue publish is HEALTHY (was believed blocked)
npmjs `@conduction/nextcloud-vue` dist-tag `beta` = **1.0.0-beta.151**. The branch `package.json` version stays low — the Release workflow bumps at publish time, so DON'T trust the branch version; check the npmjs dist-tag. pipelinq bumped to beta.151 (PR#335, auto-merged→dev) — delivers chart uuid→name + graph date-chip (nc-vue #80) + CnFormDialog semantic refs (#81, ADR-048), all live-verified.

## #267 org/supplier physical dedup — CLOSED coexist-not-merge (FALSE POSITIVES)
The flagged "duplicates" are distinct domain entities sharing a schema.org type; a physical merge would lose data:
- softwarecatalog `organisatie` (61 objs) = collaboration/participation (`deelnames, samenwerkingtype`, no `name`) ≠ opencatalogi `organization` (1 obj) = gov-identity (`oin, rsin, tooi`).
- procest `supplier` (7 objs) = tendering + its `supplierTender/Kpi/Contract` ecosystem ≠ shillinq `Payee` (31 objs) = accounts-payable.
- `partnerOrganization` (0 objs) is NOT a dead dup — actively wired into procest `CaseSharingController`+Settings+UI. Left in place.
- ADR-048 canonical URIs bridge them without merging. DON'T physically merge.

## The real gap: marker DRIFT (fixed live + verified)
Canonical shillinq `development` already has `Payee.implements:[https://openregister.app/ns#Vendor, https://schema.org/Organization]`, but the running instance ran STALE shillinq so live schema #1059 had no markers → cross-app resolution silently failed. Fix: additive `implements` marker applied to live Payee (backed up `oc_openregister_schemas` first; existing config preserved). `GET resolve-by-implements?uri=https://openregister.app/ns%23Vendor` → `{resolved:true, schema:1059 Payee, register:264 shillinq}`; same for schema.org/Organization. pipelinq `product.vendor` (referenceSemanticType ns#Vendor, live schema #66) now resolves end-to-end. Live marker is a manual sync; a proper shillinq redeploy applies it durably (canonical code already correct).

## procest#155 — key-drift FIXED (PR#156), ori-consume FALSE PREMISE
- **Key drift FIXED:** renamed 77 `x-schema-org-type`→`x-schema-org` (7 schema JSONs `procest_register.json` base + 6 `register.d` fragments, + 2 live specs). Fleet census: procest was the SOLE outlier — shillinq uses `x-schema-org` 505×, hrmq 5×, OR 1×. OR's `JsonLdContextService::getImplementedTypes` (the dedup/resolver) reads `x-schema-org` ∪ `configuration.implements` ∪ `jsonld.type` — NOTHING in OR/hydra-gates/any-app reads `x-schema-org-type`. So procest schemas were invisible to OR's cross-app dedup/link; the rename ENABLES them, breaks nothing.
- **ori-consume = FALSE PREMISE (no action):** OR's `lib/Settings/ori_register.json` is a dev MOCK (`type:"mock", app:"openregister"`, "fictional council data for dev/testing"); procest's is its REAL app register (`type:"application"`) wired into `WorkflowStepAuthorizationResolver`. Nothing canonical to consume. The "stale byte-copy / raadslid→Person" audit note was INACCURATE (neither copy carries schema.org markers).
- Optional future (not drift): annotate procest ori schemas (`raadslid→schema.org/Person`, `fractie→Organization`, `vergadering→Event`, `stemming→VoteAction`).

## Parked (product-owner declined)
openregister#265 (raw-DB-table object-source provider), #266 (Unified-Search object-source provider) — ADR-049 follow-ons, "keep it as is".
