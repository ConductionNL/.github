---
name: tender-relevance-scores-and-categories-miss-product-demand
description: "tender_app_relevance scores and tender category tags are unreliable for finding a product's demand tenders; search tender names and requirement text by word-boundary keyword instead"
metadata:
  type: reference
  node_type: memory
  hub: hub_patterns-research-and-reasoning
  harvested_from: 726ab783-c245-417f-a019-4e0b46e189f6.md
  harvest_run: 2026-11-30-0900
  visibility: public
---

26 Sep 2026, parity wave 5:
- For openconnector/integriq, `tender_app_relevance` scored office furniture 0.7.
- keepiq's password-manager tenders (SURF 334533, Eindhoven 295007) sit under categories not-relevant, iam and dms, with `eisen_count` 0 and no `tender_documents`.
- portaliq has no burgerportaal category; a bare "loket" search matched only energieloket.

What worked: word-boundary searches over tender names and requirement text for product names and domain terms (portaal, mijn omgeving, PIP, Berichtenbox), then reading each hit.

Related: a private note
