---
name: rate-limit-starved-shards-were-looping-not-slow
description: "The 641/641/641 crawl was not losing its PAGE — refused shards never started; the COMPLETED ones repeated every run and ate the budget"
metadata:
  node_type: memory
  type: reference
  originSessionId: f99d909d-3dee-49ba-9cfc-922b431df8d3
  modified: 2026-08-14T08:13:33.801Z
  hub: hub_patterns-research-and-reasoning
  visibility: public
---

I wrote a plan whose step 1 was "persist which page a cancelled shard reached",
citing three publiccode crawl runs 65 s apart that each returned the same 641
repositories. **The diagnosis was wrong, and the fix would have done nothing.**

`SynchronizationService::checkRateLimit()` throws **BEFORE the first request** of
a synchronisation. A refused shard therefore **never starts** and never has a
page to lose. What actually happened: shards 1-3 COMPLETED and spent the whole
`code_search` budget (10 req/min); shards 4-12 were refused at entry; the run
reported success. Re-running repeated it exactly, because the completed shards
begin again from the start every time.

🔑🔥 **The crawl was not slow, it was LOOPING.** "Waiting longer" and "resume the
page" both address a crawl that is making progress too slowly. This one was
making the same progress, forever.

🔑 The fix is that the run must not END. Suspending instead of cancelling uses
machinery already present: **the engine does not advance the marking for a
suspended step**, so on resume that node runs again while the shards that
already completed do not. Starvation stops being POSSIBLE rather than becoming
less likely.

⚠️ Wait time must be clamped at BOTH ends. A reset already in the past makes the
run due immediately and spins against a source still refusing it; an
epoch/milliseconds mix-up in `X-RateLimit-Reset` reads as a reset tens of
thousands of years out and looks exactly like the run having quietly died.
Shipped 60 s floor / 1 h ceiling.

⚠️ Catch the rate-limit refusal AHEAD of the generic handler: an
`onError: continue` policy would otherwise skip past it, which reads as "this
shard found nothing" rather than "this shard was not allowed to look".

🔑 **openconnector could not page CKAN at all.** `getNextPage()` only ever
substituted a page INDEX (`page=1,2,3`); CKAN/OData/Solr want an OFFSET. Handing
an offset source an index does not fail — `start=1,2,3` at 100 rows returns
windows overlapping by 99, so the crawl re-reads nearly the same records,
terminates normally, and reports a healthy run that fetched a fraction of the
corpus. Added `paginationMode: offset` (openconnector `884a5705`).

Benchmark target that replaces GitHub: **data.overheid.nl CKAN, 19,822
datasets**, `rows`/`start`, `result.count` up front, 0.60-0.69 s/page stable.
GitHub spans 1,450-2,365 ms for ONE page — any A/B under n≈20 against it is noise.

Related: [[flow-sync-node-fans-out-per-item]] ·
[[flow-suspend-resume-existed-with-one-consumer]]
