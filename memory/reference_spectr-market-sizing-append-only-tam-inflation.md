---
name: spectr-market-sizing-append-only-tam-inflation
description: "market_sizing_estimates is APPEND-ONLY (row per app per run) — SUM(tam_eur) sums history and inflates TAM ~68%, unevenly, distorting the ranking. Consume DISTINCT ON latest."
metadata:
  node_type: memory
  type: reference
  originSessionId: c33236ae-3f5a-4d77-9f87-59fed40167c9
  modified: 2026-07-28T06:03:18.030Z
  hub: hub_patterns-research-and-reasoning
  visibility: public
---

2026-07-28, re-running the decision layer after the corpus doubled
(98,470 → **226,709 tenders**).

🔑🔥 **`market_sizing_estimates` is an append-only HISTORY table.**
`compute_market_sizing.py` INSERTs a fresh row per app on every run — 170 rows
across 62 apps and three run dates when found (224 rows after that day's run).
`compute_priority_scorecard.py` did `SUM(tam_eur) GROUP BY app_slug`, which
**adds historical snapshots together**: portfolio TAM read 68% higher than
the newest estimates. One app alone carried
three rows, all summed into the figure on the App Priority
page).

**The damage was the UNEVENNESS, not the headline.** An app sized three times
was inflated ~3×; a newly-added app not at all — so it distorted the *ranking*.
Fix (PRs #84/#85, dev+main): `SELECT DISTINCT ON (app_slug) app_slug, tam_eur
… ORDER BY app_slug, calculated_at DESC`. The rollup grouping still sums across
an app's absorbed children — that aggregation IS intended.

TAM = `COALESCE(SUM(contract_value),0)/2` over
24mo of matching categories — a pure sum, **no median imputation**, so adding
unvalued tenders cannot inflate it.

⚠️ **contract_value is SPARSE and source-skewed** — only **9.7%** of tenders
carry one. TenderNed (137,964 tenders = the biggest and most NL-relevant
source) has **1.0%**; poland-bzp / belgium / canada-canadabuys are **0%**;
us-sam 99.4%, spain-placsp 71.6%. So TAM is effectively driven by
Spain+US+Austria value data, NOT by the Dutch market — treat NL TAM as
under-measured, not absent.


Also: segment classification of the 128,239 new tenders ran clean and the new
rows classify BETTER — fallback dropped 46% → 28% corpus-wide because the newer
tenders carry richer org/description text.

⚠️ **`pgrep -f '<pattern>'` self-match**: a chain script that waits with
`while pgrep -f 'classify_tender_segments_fast'` deadlocked because the shell
that CREATED it via heredoc had that pattern in its own command line. 15 min
lost. Use a PID file, or match on something absent from the creating command.

See [[spectr-classifier-erp-inkoop-overmatch-phantom-tam]],
[[spectr-doc-pipeline-null-format-blocks-parsing]],
[[spectr-improvement-wave-2026-07-27]].
