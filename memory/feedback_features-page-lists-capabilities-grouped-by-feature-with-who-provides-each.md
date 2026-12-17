---
name: features-page-lists-capabilities-grouped-by-feature-with-who-provides-each
description: "Ruben, about 21 Sep 2026: the features page shows a searchable capability table grouped by feature, says who provides each capability (the app, Nextcloud or another app), and is driven by the JSON"
metadata:
  type: feedback
  node_type: memory
  hub: working-style
  harvested_from: 726ab783-c245-417f-a019-4e0b46e189f6.md
  harvest_run: 2026-11-30-0900
  visibility: public
---

His words: "features should bundle capablities, but users might still be looking for capabilites instead of features so we should have both on the features page ... searchabe but also grouped by feature ... for each cabalility how it is provided (dossiq, nextcloud, or other nc app) ... base the features page on the json".

- Built in dossiq#3088: every row in `src/data/capabilityComparison.json` gained `provider`, `providerHow`, `feature`, `featureConfidence` (high/medium/low), plus top-level `providers` (kind `self|app|platform`) and `features` dictionaries.
- Library: nextcloud-vue#1254 `CnCapabilityTable` (accent-insensitive search, group-by feature or area). Provided-by shown as a word, never colour alone.
- Unmapped rows go to a visible "Not yet mapped to a feature" group; never drop a row.
- 7 Oct 2026 the competitor comparison itself moved to the app's website.

**Why:** buyers look for a specific capability, not our feature names; the provider column shows we lean on sibling apps.
**How to apply:** derive the provider from evidence and record how in `providerHow`; flag low-confidence mappings rather than hiding them.

Related: [[the-capability-comparison-belongs-on-the-apps-website]], [[feature-page-commercial-overlay]]
