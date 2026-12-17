---
name: a-research-agent-without-sources-writes-one-template-for-every-vendor
description: "Asked to write competitor features and SWOT 'from their docs', an agent on a token budget wrote 229 features and 81 SWOT rows from general knowledge, one template repeated across vendors; per-vendor verification corrected or deleted most of them."
metadata:
  type: reference
  node_type: memory
  hub: hub_patterns-research-and-reasoning
  harvested_from: 18e94c2f-64f5-4fb7-8d75-1da70eb62f9a.md
  visibility: public
---

2026-09-28, opencatalogi research refresh in the intelligence DB: the competitors agent added 27 direct competitors with 8-10 features and 3 SWOT rows each. Its own doubts said the content came "from general domain knowledge" because reading 27 vendors' docs was outside its search budget. The rows were marked `[Unverified]`, then two verification agents read vendor sources:
- the 11 Dutch Woo vendors: all 124 rows came from one generic template; most did not hold for any single vendor (GPP-Woo is an open-source Dimpact platform, not lock-in; Woogle is a citizen search engine nobody buys). Every vendor row said the Woo has 13 information categories; it has 17.
- the open-data portals: CKAN-based portals held up, but Dataportal.se runs EntryScape, not CKAN, and the Hamburg and Bremen transparency portals had been given Dutch Woo terms (TOOI, KOOP delivery) that do not apply under HmbTG/BremIFG.

**How to apply:** research rows written without a cited source per row are hypotheses; store them marked unverified or not at all. Budget per-vendor source reading into the brief, and treat near-identical rows across vendors as the tell. Shared lists of statutory facts (category counts, laws) get one check against the primary source.

Related: a private note [[an-agent-handed-an-empty-value-invents-one]]
