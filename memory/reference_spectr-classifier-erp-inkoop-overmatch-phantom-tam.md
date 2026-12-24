---
name: spectr-classifier-erp-inkoop-overmatch-phantom-tam
description: "Spectr classify_tenders_fast.py substring keyword bug: bare 'erp'/'aanbesteding' mis-filed ~7,600 tenders → €9.4B PHANTOM TAM on shillinq; fixed + demand must be category-gated"
metadata:
  node_type: memory
  type: reference
  originSessionId: 77f464f5-fc3a-4a28-8a74-cd276288495d
  modified: 2026-07-27T12:28:31.537Z
  hub: hub_patterns-research-and-reasoning
  visibility: public
---

`classify_tenders_fast.py` matched category keywords by naive `kw in combined`
substring. Two keywords were corpus-scale poison:
- **`erp`** (3-char) matched inside Dutch **ontwerp** (design), **onderwerp**
  (subject), **enterprise**, **interpret** → erp bucket was 89% false (5,099
  filed, 567 real).
- **`aanbesteding`** IS the Dutch word for "procurement" → appears in nearly
  every NL notice → inkoop bucket 98% false (3,094 filed, 61 real e-procurement).

Both categories roll into **shillinq** (ERP). The false rows dragged
`contract_value` into shillinq's market sizing → **a phantom TAM about 20x the honest
number** (erp/inkoop cleaned). This was THE biggest integrity defect in
the scorecard.

**Fix (shipped, uncommitted in repo):** added `WORD_BOUNDARY_KEYWORDS =
{'erp','crm','vth','sso','esb','ppm'}` matched via `re.search(r'\b'+kw+r'\b',...)`;
removed bare `aanbesteding` (kept `aanbestedingssysteem/-platform/-software`);
added `--reclassify-broken` mode that re-runs ONLY erp+inkoop rows so
manually-curated categories NOT in CATEGORY_RULES (besluitvorming,
raadsinformatie, sociaal-domein) are never clobbered. 🔑 When adding acronym
keywords, ALWAYS word-boundary short ones — same trap bit a would-be bare
`woo`/`wob` ("woon-"=housing). See [[or-findall-limit-zero-and-nested-filters]]
theme: mocks/heuristics more permissive than reality.

**🔑🔑 Second, subtler defect found same session:** demand_score used RAW
`tender_app_relevance` count, NOT category-gated → shillinq 15,991 relevance rows
vs **2,138** once gated to its own categories. The classifier fix only bites if
BOTH market AND demand are double-gated on `tender_app_relevance.app_slug AND
tenders.category_slug IN app.categories`. Market already was (compute_market_sizing);
demand was not. Rescore now gates both.

**Value wall (flag 3):** TenderNed API publishes NO contract_value (137,964 rows,
1% valued); above-threshold NL notices go to TED (only 6k in corpus); tender_awards
don't cover NL (0 fillable). Real-value extraction is INFEASIBLE at scale — a data
wall, not a bug. Resolution = category-median (≥5 real samples) + global-median
fallback estimates into `estimated_value_eur/value_low_eur/value_high_eur` with
`value_source`, **contract_value LEFT NULL** so real vs estimated is always
distinguishable (user's explicit rule). ~31.8k rows estimated + 21,969 real.

The rescored board is kept in the private market-intelligence data.
Supersedes a private note.
