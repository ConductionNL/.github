---
name: ted-carries-winner-names-spectr-never-syncs-them
description: "TED's organisation-name-tenderer holds the actual award winner and spectr never syncs it — tenders.winner is 97% empty for NL, making every 'who won' question unanswerable from the DB alone; plus a 2x value-doubling bug on 354 rows"
metadata:
  node_type: memory
  type: reference
  originSessionId: a37eec63-1b55-4ea4-8e2f-312846e9a4a5
  modified: 2026-07-31T12:13:12.233Z
  hub: hub_patterns-research-and-reasoning
  visibility: public
---

2026-07-31. Asked what amounts two named vendors win in one tender category,
tenders", the spectr DB returned **zero rows** for both vendors. That was a
false zero of the second kind — the lookup could not have matched.

🔑🔥 **`tenders.winner` is populated on 1,669 of 56,837 NL award notices
(2.9%).** `tender_awards` holds 12,692 rows but only **19 with
`vendor_country='NL'`** (it is a PL/FR table — 6,407/5,257). Positive control
first: `vendor_name ilike '%centric%'` returns Centric/Visma rows, so the table
is real, just empty for NL. Neither TenderNed endpoint carries a winner at all
(same root cause as [[tenderned-has-no-values-use-ted-crossref]] for
values), and `ted_notice_values` stores only `nd, total_value, currency,
publication_date, notice_type, buyer_name, country` — **no vendor column**.

🔑🔥 **The winner IS on TED, in `organisation-name-tenderer`.** The existing
`ted_number` → ND join already links 38,485 NL tenders; the value backfill just
never requested the tenderer field. One POST recovers it:
```
POST https://api.ted.europa.eu/v3/notices/search
{"query":"organisation-name-tenderer~\"eData\"",
 "fields":["ND","notice-title","organisation-name-tenderer",
           "organisation-name-buyer","total-value","publication-date","notice-type"]}
```
⚠️ `=` is exact and returns `totalNoticeCount: null` (silent empty) — **use `~`**.
⚠️ 429s after ~6 rapid queries; needs sleep + backoff, `paginationMode:
ITERATION`.
⚠️ Structured tenderer names only exist from **eForms (~Oct 2023)** onward, so
a low hit count for a vendor is partly an artefact of the eForms cutover, not
market absence.
⚠️ `notice-title` comes back as a multilingual blob (Hungarian/Latvian first);
the original Dutch name is the tail after the last `–`.

⚠️🔥 **There is NO "value-doubling" bug — I claimed one and was wrong.** 354 NL
rows have `contract_value` exactly 2× the TED `total_value`, which looked like
a summation bug. It is not: Dutch framework notices routinely cap call-offs at
**200% of the estimate**, so ceiling = 2 × estimate is a *convention*, and the
exact-2× ratio is the fingerprint of that convention, not of arithmetic.
`link_ted_values.stage_link` assigns `pool[nd]` verbatim and only touches
`contract_value IS NULL` rows — it cannot double anything. **A suspiciously
round ratio is a hypothesis, not a finding — read the source document.**

🔑 Chasing it surfaced two REAL defects, both "a number that is not a contract
value lands in `contract_value`". **Fixed 2026-07-31** (uncommitted, branch
`development` of `concurrentie-analyse`).

**(a) Framework ceiling read as an award** — `extract_tenderned_pdf_values.py`
`AWARDED_ANCHORS` substring-matches, so `"totale waarde van de opdracht"` hit
`"totale waarde van de opdracht**en** … is **gemaximeerd op** € 680.000,-"`.
Fix = word-boundary anchors `re.escape(a) + r"(?![a-z])"` + reject when the
anchor→amount window holds ceiling language (`gemaximeerd`, `maximumwaarde`,
`ten hoogste`, `plafond`, …), `continue` not `return` so a later genuine award
still wins. ⚠️ Blast radius measured by re-running BOTH logics over all 143
PDF-sourced notices: **exactly 1 row** (Arnhem, €680k → NULL). I had guessed
"€479M affected" from the population size — **measure, don't extrapolate from
the denominator.**

**(b) 🔥🔥 No FLOOR on the value pipeline — this is the big one.**
`fill_value_estimates.py` defined a real sample as `contract_value > 0`, and
`sync_ted_nl_values.py` had only `MAX_PLAUSIBLE_EUR`. **12,164 of 59,774 TED
pool rows (20%) are under €1000**: 7,671 at exactly `1.0`, 1,898 at `0.0`,
1,171 at `0.01`, plus the 80–320 band which is **hourly rates on staffing
notices** (Rotterdam "SOC Analist" 319.60, "Programmeur" 100.0). They cost
nothing in a SUM but they are counted as percentile samples, so every category
median is dragged DOWN: global median 449,264 → **560,000 (+25%)**, p25 98,508
→ 174,262 (+77%), dms +44%, crm +48%, sociaal-domein +66%, contractbeheer +49%.
That median is then written to **30,054 tenders / €20.96B of
`estimated_value_eur`** — i.e. spectr's imputed TAM is understated by roughly a
third. Fix = `MIN_PLAUSIBLE_EUR = 1000` in both files.
⚠️ Re-imputation is NOT automatic: the UPDATE only fills
`estimated_value_eur IS NULL OR = 0`, so repairing the 30,054 needs an explicit
reset first.
⚠️ Also latent: a published `estimated_value` does NOT take precedence over an
imputed `estimated_value_eur` (Arnhem held 340,000 published beside 508,731.70
`category_median`).

⚠️ Sentinel floor still bites here: Gemeente Zwolle's award (`738499-2024`)
carries `total_value = 1` — an award-criterion weighting, not a price. Apply the
≥ €1000 floor before summing.

🔑 **A THIRD defect, the biggest, found only by spot-checking rows where the
stored value disagreed with TED:** `link_ted_values` wrote TED `total-value`
into `contract_value` for **every notice type**, but `cn-*` (call for
competition) and `pin-*` (prior information) are PRE-AWARD — their amount is a
`geraamde waarde`. Amsterdam "LS Buurtaanpak" `cn-standard` = €3.6B of estimate
counted as realised spend. **984 rows / €26.34B.** Only `can-*` + `veat`
announce awards. ⚠️ TED `total-value` is NOT uniformly an award — on a framework
CAN it can be `MaximumValueAmount`/`EstimatedOverallContractAmount` with no
award disclosed at all (Arnhem). **Never treat one TED amount field as one
semantic.**

**Shipped as PR #91** (ConductionNL/market-intelligence → development), all
four fixes + data repair applied: corpus `contract_value` €537.01B → **€510.67B**,
`estimated_value_eur` €26.43B → €44.08B, **NL award winner coverage 2.9% →
41.0%** (21,640 winners written). TAM falls where pre-award estimates
concentrated — portaliq -54%, shillinq -24%, decidesk -21%, pipelinq -17%,
launchpad/procest -13%, openregister ~0%. 🔑 Four scripts existed but were in
**no workflow** (`fill_value_estimates`, `compute_nextcloud_reach`,
`extract_tenderned_pdf_values`) — check the scheduler, not just the repo.
⚠️ `docker exec` WITHOUT `-i` silently discards a heredoc → my DELETE/UPDATE
reported nothing and I nearly read it as "already clean".


See [[spectr-market-sizing-append-only-tam-inflation]],
[[spec-wording-a-noop-satisfies]] (positive control before trusting a
zero).
