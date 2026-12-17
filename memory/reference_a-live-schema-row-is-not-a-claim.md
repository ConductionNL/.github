---
name: a-live-schema-row-is-not-a-claim
description: Measuring schema collisions from live rows counted six stale rows as collisions and scored one pair 1.00 that actually shares zero fields; only the app tree says what an app claims.
metadata:
  node_type: memory
  type: reference
  originSessionId: 5590796c-35dc-42c0-b6bc-28ed3af4e28f
  modified: 2026-09-05T14:50:04.819Z
  hub: hub_ci-probe-design
  visibility: public
---

Counting cross-app schema slug collisions from `oc_openregister_schemas` on a
loaded instance gives a number that looks authoritative and is wrong in both
directions. `ImportHandler` unions schema ids and **never removes one**, so a
live row survives long after the app stopped declaring it.

Measured 2026-09-05 on an instance carrying 19 apps:

| measured from | collisions |
|---|---|
| live rows | 24 |
| what the apps actually declare | **18** |

Six of the live "collisions" (`document`, `menu`, `page`, `organization`, and
two more) had **no claimant at all** — opencatalogi's retired CMS, still
present. The fix for those is `occ openregister:schemas:prune-retired`, not a
rename. Renaming them would have been work against schemas nothing declares.

## The 1.00 is the tell

Worse than the count: comparing property sets from live rows scored
`mandate` (dossiq vs shillinq) at Jaccard **1.00** — 13 identical fields,
identical descriptions. I published "consolidate, the apps already agree".

It was shillinq's schema compared against a **dossiq row holding shillinq's
content**. dossiq declares a 10-field administrative-law mandaat
(`competenceType`, `mandateNumber`, `legalBasis`); shillinq declares a 13-field
spending ceiling (`mandateCode`, `maximumAmount`, `kind_commitment`). Declared
against declared they share **zero fields** — 1.00 → 0.00, the exact opposite
recommendation.

🔑 **Two schemas built by different teams never agree perfectly.** A Jaccard of
1.00 is not evidence of a duplicate concept, it is evidence you are reading one
schema twice. Treat it as a defect in the measurement, not a finding.

🔑 **Read the app tree, not the instance**, and merge `register.d/*.json` over
the monolith the way `deepMergeConfig()` does before reading the `slug` FIELD
(the descriptor KEY differs from the slug for 424 fleet schemas, see
[[the-schema-slug-is-not-the-seed-key]]). A live instance is still worth cross-checking against —
it caught `exportjob`, which one stale clone declared and the real one did not.

⚠️ Also exclude mock/demo registers. humaniq's declares
`application: humaniq.demo`, producing **54** apparent collisions that are a
deliberate namespace — the very pattern the audit recommends.

This is the fifth time this count was wrong, always the same way: measuring one
thing and reporting it as another. See
[[counting-schema-collisions-was-wrong-three-times]] and
[[a-wrong-measurement-is-worse-than-a-short-exemption-list]].
