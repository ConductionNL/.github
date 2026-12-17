---
name: a-schema-without-an-engine-is-not-a-migration-target
description: "Move X to app Y" assumes Y can host X — measure the target before planning the move, because a declared schema with no writer is a description of a capability, not the capability
metadata:
  type: reference
  node_type: memory
  hub: hub_blast-radius
  visibility: public
---

🔴🔥 **A declared schema with no writer is not a migration target.** Twice on 2026-08-24, work planned as "move this concept from dossiq to decidiq" turned out to require BUILDING the target first.

- **`parafeerroute` → decidiq's routed-document model.** `DecisionStage` existed, was seeded (6 rows), and was read by two services — and **nothing in `lib/` ever created or updated one**. `DecisionRouteTab.vue`'s own header says *"Posture: read-only"*. There was no template to instantiate from and no per-action trail. The named target, `routedDocumentsJoin.js`, was a **red herring**: it routes documents onto a meeting AGENDA, not for sign-off.
- **`bezwaaradviescommissie` → `governance-body`.** Six blocking gaps, worst of which: no per-object `active` flag — **the one field the source app's live code reads and throws on** ("Committee is archived"). And decidiq's cross-app API was **GET-only**, so no app had a supported way to write a body at all.

🔑 **Measure the target's WRITE path, not just its schema.** The questions that settled both, in order:
1. Does anything create/update this object? (`grep` create|save|update on the slug across `lib/`)
2. Is there a seam another app can write through, or is the API read-only?
3. Property by property, what can the source say that the target cannot?

⚠️ **A name is not a match.** `routedDocumentsJoin` and `quorumRule` both looked like the answer and were not — `quorumRule` is a calculation METHOD (`majority`), which cannot express Awb 7:13's minimum member COUNT. Two fields that read alike and mean different things is the same failure as [[display-string-is-not-the-stored-value]], one layer up.

🔑 **Say so and re-scope rather than forcing the move.** The correction is cheap at planning time and expensive after a half-migration. Both were re-scoped into a decidiq-side change that builds the target (decidiq#874: four committee fields + a scoped write path; `ApprovalRoute`/`ApprovalAction` + a fail-closed engine), with the source-app migration explicitly deferred until it merges.

⚠️ **Do not take a subagent's measurements at face value.** The scoping agent reported "zero seeded decision-stage objects"; there were six. Its substance was right and one checkable number was wrong — verify the numbers you will act on.

Related: [[a-cross-app-id-reference-is-a-runtime-lookup]] · [[the-accepted-grammar-must-be-the-executable-one]]
