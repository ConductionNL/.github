---
name: tenderned-has-no-values-use-ted-crossref
description: "TenderNed's API exposes NO contract value anywhere — recover Dutch values via the pbNummerTed → TED cross-reference (and notice PDFs for national-only); incl. €12 TRILLION placeholder trap"
metadata:
  node_type: memory
  type: reference
  originSessionId: c33236ae-3f5a-4d77-9f87-59fed40167c9
  modified: 2026-07-28T09:52:56.614Z
  hub: hub_patterns-research-and-reasoning
  visibility: public
---

2026-07-28. TenderNed showed **1.0% value coverage** on 137,964 tenders —
**54,299 award notices with zero values** — while the corpus carried €199B of
`contract_value` from other countries. Ruben was right that "TenderNed has
values somewhere"; they are just not in TenderNed's API.

🔑 **Neither TenderNed endpoint returns a monetary amount.**
`sync_tenderned.py` only ever called the SEARCH endpoint
(`/papi/tenderned-rs-tns/v2/publicaties?…`) which returns 17 summary fields —
`contract_value` was **not even in its INSERT**. The per-publication DETAIL
endpoint (`…/publicaties/{id}`, 30 fields) has no amount either.

🔑🔥 **The value lives on TED, reachable via `pbNummerTed`.** ~87% of
TenderNed publications are European (119,815/137,964) and cross-publish to
TED, which carries structured values. Verified end-to-end:
```
TenderNed 261280 → detail.pbNummerTed "2022/S 094-259258"
                 → TED ND "259258-2022" → total-value 419219 EUR
```
Reference formats to normalise: canonical ND `507031-2022`, and OJS
`2022/S 179-507031` → `507031-2022`.

**TED API mechanics:** `POST https://api.ted.europa.eu/v3/notices/search`,
query `buyer-country=NLD AND publication-date>=YYYYMMDD`. ⚠️ `PAGE_NUMBER`
paging caps **page × limit at 15,000** (`SEARCH_WINDOW_TOO_WIDE`) — use
`paginationMode: ITERATION` + `iterationNextToken` for a full pull. NL since
2022 = 95,964 notices, **59,774 with values**. Field `ND` must match
`[0-9]{1,8}-[0-9]{4}`.

⚠️🔥 **€12 TRILLION placeholder trap.** Raw NL pool totalled €12.8T because
buyers enter ceiling sentinels: Gemeente Maassluis
**€9,999,999,999,999**, two Waterschap Rijn en IJssel rows at
**€999,999,999,999.99**, plus round €10B entries (Universiteit Twente ×2) and
€19.6B for small Gemeente Hardenberg. Reject `>= €10B`; the cap sits ABOVE
verified-real Dutch mega-frameworks — **Rijksinkoopsamenwerking €8.85B,
Dienst Justitiële Inrichtingen €7.41B, Schiphol €5.2B** (all genuine). After
the cut: 59,774 notices / **€769B**, plausible vs NL public procurement of
~€85B/yr.

🔑 **Keep AWARDED and ESTIMATED apart.** Notice PDFs state both:
`waarde van alle contracten toegekend in <X> Euro` = actually awarded →
`contract_value`; `geraamde waarde <X> euro exclusief btw` = pre-award
estimate → `estimated_value`. Conflating them would inflate TAM (which sums
contract_value). Also apply a **≥ €1000 floor**: `Waarde: 5` is an
award-criterion weighting, and `geraamde waarde 1 euro` is a placeholder.

**Shipped (PRs #86/#87, dev+main):** `sync/sync_ted_nl_values.py` (pool),
`link_ted_values.py` (`--link` join + `--fetch-refs` harvest of pbNummerTed
for award notices), `extract_tenderned_pdf_values.py` (national-only ~13%,
value only in the PDF at `…/publicaties/{id}/pdf`), and `sync_tenderned.py`
now captures the TED reference at sync time so new award notices arrive
linkable. Only award notices (AGO/EF29) ever carry an awarded value — an open
call has none until it closes, so "100% of tenders" is not a meaningful target;
"% of award notices" is.

## Outcome (2026-07-28, backfill run)

Award-notice value coverage **0% → 40.3%** (22,642 / 56,241); TenderNed overall
**1.0% → 16%+**; corpus **9.7% → ~19%**. NL now carries **€267.6B of the
€446.6B** corpus contract value — i.e. the Dutch market went from invisible to
**60% of all value in the model**, which is what you'd expect for a
NL-focused portfolio and is the whole point of the exercise.

PDF path on 3,000 national notices: **711 awarded + 1,029 estimated**, 0 fetch
failures — note estimates OUTNUMBER awards, which is exactly why they must stay
in separate columns.

(app scoreboard removed; kept in hydra)

Weekly refresh wired into the sync (PRs #88/#89) — pool refresh + 1500
ref-harvests + join per run, so the backlog drains over successive weeks and
new award notices arrive already referenced.

⚠️ **OR `configurations/import` answers `"Import successful"` with EMPTY
`imported` arrays when the objects already exist** (idempotent skip by slug) —
a 200 there proves NOTHING was written. Verify the object itself. Found while
closing `manifest-credentials-doffin`; the live Source had to be inspected via
`/api/objects/openconnector/source` (OC entities are OR objects, there is no
`oc_openconnector_sources` table).

🔑 **OC brokered-source contract** (`BrokeredCallService`): the canonical path
is **`configuration.authentication.credentialRef`**, read from the MERGED
source config; inner form `{credentialId}` XOR `{credentialName}`; ANY sibling
key inside `authentication` is rejected. spectr's draft had put it at the
Source ROOT with `auth: "apikey"` — silently ignored, the Source would have
dispatched UNAUTHENTICATED. Fixed 2026-07-28.

See [[spectr-market-sizing-append-only-tam-inflation]],
[[spectr-classifier-erp-inkoop-overmatch-phantom-tam]].
