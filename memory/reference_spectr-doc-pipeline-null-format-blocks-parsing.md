---
name: spectr-doc-pipeline-null-format-blocks-parsing
description: "Spectr doc pipeline: extensionless TenderNed downloads leave file_format NULL → parse_all_docs silently skips them (14k docs); half the 'backlog' was phantom rows with no file on disk"
metadata:
  node_type: memory
  type: reference
  originSessionId: c33236ae-3f5a-4d77-9f87-59fed40167c9
  modified: 2026-07-27T20:43:33.521Z
  hub: hub_patterns-research-and-reasoning
  visibility: public
---

2026-07-27, answering "do we have more data to collect?": the biggest
remaining collection gap was **not** more sources — it was the document→
requirements pipeline silently not running.

**The bug.** `download_tender_docs.py` derives `file_format` from the
filename extension, but TenderNed (and Belgium) serve **extensionless
filenames** (`Uitnodiging tot Inschrijving`, `TN603184 - EF16 Aankondiging…`).
So `file_format` stayed NULL for **14,332** rows, and `parse_all_docs.py`
filters `file_format IN ('pdf','docx','xlsx','xls')` → it selected ZERO of
them and exited reporting success. Classic green-but-dead: a parse run over
a 30k-document corpus printed a clean quality report having parsed nothing.

**Fix (PRs #71/#72, merged dev+main):** `scripts/classify_doc_formats.py`
sniffs magic bytes — `%PDF`; OOXML zip (member prefix `word/`→docx,
`xl/`→xlsx); OLE2 `D0CF11E0` (`Workbook`→xls, `WordDocument`→doc); plain
`PK`→zip. Wired into `pipeline.py` phase_download as
**classify → unpack_zips → classify** (second pass formats the extracted zip
members; unpack_zips selects on `file_format='zip'`, so ordering is
load-bearing).

🔑 **Half the "backlog" was phantom.** Of 14,332 NULL-format rows, **7,467
had no file on disk at all** (`filepath` points at
`concurrentie-analyse/tenders/docs/<tender>/<name>` — never downloaded on
this machine, or purged by `cleanup_parsed_docs.py`). `--mark-missing`
stamps them `parse_status='skipped'`, `parse_error='file missing on disk'`
so they stop inflating every backlog count. Only **198** were real,
unparsed, on-disk documents.

**Yield after the fix (live):** the parse pass immediately extracted
**+4,744 requirements** (157,991 → 162,735) from that small batch —
e.g. 124 reqs from one klantcontact market consultation, 147 from a
raamovereenkomst. Then map→link produced **30,265 requirements matched to
77,491 story links**. So per-document yield is high; the constraint is
download+parse throughput, not source coverage.

**Real remaining frontier (not a bug, just work):** ~6,000 synced tenders
have **no documents downloaded**; `download_tender_docs.py` does **100
tenders/run** (~8 min, ~190 docs) → ~60 runs. Run it in a guarded loop
(stop if `df` free < 20G). Also open: **7,211 docs `parse_status='fail'`**
(the AI re-parse path — should route through hermiq now, needs
`analyze_batch.py` ported off the old container path).

**Session totals after the fix (2026-07-27, PRs #71-#76 all merged dev+main):**
requirements **157,991 → 180,096 (+22,105)**, tenders-with-requirements
838 → 938, canonical_features **38,558 → 45,889 (+7,331)**, story_requirements
→ 1,227,967, docs parsed ok → 4,092. Board top-3 unchanged
(shillinq/launchpad/procest); **decidesk rose to #4** on the new evidence.

**Download frontier is EXHAUSTED, not merely paused:** a 12-batch guarded
campaign (100 tenders/batch) collected ~1,700 docs in the first 3 batches
then returned `{"documents": 0}` with `HTTP 404` for every tender — older
TenderNed publications are gone upstream. Don't keep looping the downloader
expecting yield; the remaining ~5k document-less tenders are mostly dead
upstream.

**Harvest fetcher was ALSO green-but-dead-ish (PRs #75/#76).** 600-source run
fetched only 53 (8.8%). The failures were NOT dead links — same URLs returned
200 to curl. Three real causes fixed: (1) urllib sent a browser UA but **no
Accept / Accept-Language / Sec-Fetch-\*** headers = the exact fingerprint WAFs
reject → send a full browser header set; (2) **302 "infinite loop"** = sites
redirecting through a cookie-setting endpoint, default opener keeps no
cookies → `HTTPCookieProcessor`; (3) **429** unhandled → honour `Retry-After`
(cap 30s) + one retry. Measured **8.8% → 16%**. Residual hard Cloudflare
blocks need a real browser (the Playwright pool) — not attempted.

## Harvest stage-3: browser + PDF (PRs #77-#80, merged dev+main)

**A real browser is NOT the unlock for blocked sources.** Measured, don't
assume: `scripts/browser_fetch.js` (Node/Playwright renders) +
`harvest_with_browser.py` (Python owns the DB, reuses the HTTP harvester's
strip/extract/merge so all paths emit identical features). Over 400 sources:
**ok 88 (22%), blocked 198 (50%), thin 78, download 19, error 17, +903
features.** Only ~4 points better than the fixed HTTP fetcher — **Cloudflare's
interactive check does not clear for an automated browser either** (verified
live on staffbase / tcs / mdpi / g2: "Just a moment…" never resolves, 403
persists). 🔑 The durable win is BOOKKEEPING: every terminal outcome is written
to `external_sources.ai_last_error` as `harvest:<verdict>` + `processed=-1`,
so blocked/dead URLs permanently leave the backlog instead of being re-fetched
every run.

🔑🔥 **The real find was PDFs.** PDF sources fell through EVERY path (HTTP
rejects non-text content-types; the browser aborts navigation with "Download
is starting") — yet they are the most substantive sources in the set:
**20k-150k chars each vs 5-9k for a typical HTML page** (OECD/VNG/NDI/arXiv
reports). `harvest_pdf_sources.py` (pdfplumber, 25MB/60-page caps) got
**46 ok / 12 fetch-failed / 1 thin, +473 features** on the first pass.
Lesson: when a fetcher reports "unreachable", check WHAT the URL is before
building a bigger fetcher.

Gotchas hit: `url ILIKE 'http%'` must be `'http%%'` when psycopg2 params are
present; Playwright refuses to launch when its pinned browser revision is
absent — resolve any installed revision from the shared `ms-playwright` cache
(`executablePath`) instead of a ~500MB `npx playwright install`; worktree
creation on this repo needs `GIT_LFS_SKIP_SMUDGE=1` or it smudges the 413MB
pgdump.

## Final wave totals (2026-07-27) + the co-ownership bug

Collection: requirements **157,991 → 180,096**, canonical_features **38,558 →
49,345**, story_requirements **1,142,609 → 1,268,375**, external sources
harvested **3,863 → 4,851** (604 classified terminal, backlog 1,879 → 325).
`link_external_sources_v2` matched **47,961 / 50,805 features (94.4%)** —
⚠️ it needs **>15 min uncapped**; a `timeout 900` wrapper killed it before its
commit phase and silently wrote NOTHING (15 min wasted, no partial state).

🔑🔥 **`app_priority_scorecard` is CO-OWNED — never TRUNCATE it.** A second
producer maintains six Nextcloud-Serviceable-Market columns on the same rows
(`nsm_eur`, `nc_share`, `nsm_signal_tenders`, `nsm_structural_eur`,
`displacement_index`, `inc_eur_user_mo`). `compute_priority_scorecard.py` did
TRUNCATE + partial INSERT, so **every weekly CI run from main would have
nulled all six** — latent production data loss, found only by diffing the
table before re-scoring. Fixed (PRs #82/#83): `CREATE UNIQUE INDEX IF NOT
EXISTS` on `app_slug` (the table has been rebuilt WITHOUT a PK more than
once), delete only genuinely-departed portfolio rows *and log the count*,
then `ON CONFLICT (app_slug) DO UPDATE` the owned columns only. Verified:
scores updated while NSM survived.

**Board after folding the new evidence: launchpad TOOK #1 (0.806) from
shillinq (0.805)** — launchpad's gap-fit went to 1.000 — then procest 0.748,
decidesk 0.694, openregister 0.673, pipelinq 0.670.

See [[spectr-improvement-wave-2026-07-27]],
[[spectr-storage-and-hermiq-research-logged]],
[[spectr-classifier-erp-inkoop-overmatch-phantom-tam]].
