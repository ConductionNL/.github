---
name: sync-endpoints-db
description: "Sync / flow · public endpoints · DB + instance health"
metadata:
  type: reference
  node_type: memory
  hub: hub_patterns-research-and-reasoning
  visibility: public
---
# Sync / flow · public endpoints · DB + instance health

> Split out of MEMORY.md 2026-08-15 to keep the index under budget. Each
> line keeps its own topic-file link.

## Sync / flow / rate limiting
- 🔴🔥🔥🔥 **✅ RESOLVED — "xxllnc wants Digest" was OUR OWN Twig autoescape bug** → [twig-autoescape-corrupted-credentials](reference_twig-autoescape-corrupted-every-credential.md). `CallService`'s header/config `Environment` had NO `autoescape:false` (its sibling `pathTwig` did, 3 lines below, comment and all) — every `&`/`<`/`>`/`"`/`'` in a secret left the process HTML-escaped. **The credential broker was correct at EVERY hop the whole time** (write, ciphertext, decrypt, resolveInjectable()) — chased for a full session. 🔑🔥🔥 **an instrument built downstream of the bug cannot see the bug**: "no key" vs "bogus key" vs "real key" were 3 DIFFERENT CORRUPTED BYTES, so "indistinguishable" proved nothing. Real host now 200s with real data, same interface ID. ⚠️ **also cost a WRONG-BRANCH push** — `git push origin development` silently pushed a stale unrelated local branch while HEAD sat 2 commits ahead unpushed; ✅ use `git push origin HEAD:development`.
- 🔴🔥🔥 **A RUNNING SYNC IS INVISIBLE** → [running-sync-invisible](reference_a-running-sync-is-invisible.md) — `status` null, **0** traces `running` mid-flight, log lands at the END, `/run` **blocks**. 🔑 **`flow_run` already has running/success/failed** — reuse it. ⚠️ **`startAsyncFileFetching()` is NOT async.**
- 🔥🔥 **Files stream to a temp file and the SAVE streams too — do NOT batch file saves.** ✅ `configuration.maxFileSize` refuses at **`on_headers`**; the schema's `maxSize` fires **after the whole file is on disk**.
- 🔑🔥🔥 **Parallel file fetch = 1.43×; files still MORE THAN DOUBLE the sync** → [parallel-file-fetch](reference_parallel-file-fetch-measured.md) — ~220ms/file is the **SERIAL save**. 🔴 **I called `fetch_file` broken twice; both were my test** — it logs "Successfully applied" while writing ZERO files.
- 🔴🔥🔥🔥 **`saveObjects()` was 40× SLOWER PER ROW than `saveObject()`** → [bulk-save-40x](reference_bulk-save-was-40x-slower-than-single-save.md); pass BOTH register+schema → 263× faster. 🔴 **chained `synchronization-run` nodes MULTIPLY** → [sync-fans-out](reference_flow-sync-node-fans-out-per-item.md).
- 🔑🔥🔥 **Resume ALREADY EXISTED — `WaitNode` its ONLY consumer** → [suspend-resume](reference_flow-suspend-resume-existed-with-one-consumer.md). 🔴 **"cancelled shard loses its page" was WRONG** → [starved-shards](reference_rate-limit-starved-shards-were-looping-not-slow.md): **not slow — LOOPING.**

## Public endpoints / throttling (08-14/15) — ✅ 361 public, 0 unthrottled, gate-82 live, ADR-081/082
- 📋 [two-forms-of-publicpage](reference_two-forms-of-publicpage.md) · [bruteforce-disable-flag](reference_bruteforce-disable-flag-is-not-a-kill-switch.md) · [apphost-routes-duplicate-names](reference_apphost-routes-rejects-duplicate-names.md) · [throttle-wrong-layer](reference_throttle-measured-at-wrong-layer.md) · [harness-mixes-branches](reference_verify-harness-mixes-branches.md).
- 🔴🔥🔥🔥 **`#[PublicPage]` AND `@PublicPage` are BOTH honoured — a sweep counting one reports ZERO for the other** (199 invisible). 🔑 **proved by curl, not by reading.**
- 🔴🔥🔥🔥 **A guard nobody has watched refuse is a guard nobody has tested** — the deny test returned **200, not 403**; shillinq's widget gated `services`+`appointments` but **not `slots`** (the third door). ⚠️ grepping for a guard's SHAPE finds the wrong set BOTH ways. ✅ **ADR-081's list was NAMED, not read — 4 of 21 qualify.**

## DB growth / instance health (08-14)
- 🔴🔥🔥 **localhost:8080 down = postgres EXITED, not DNS** → [wsl-stale-bind-mount](reference_wsl-stale-bind-mount-kills-postgres.md); fix with `up -d --force-recreate --no-deps db`. ⚠️ **`docker exec` without `-i` DISCARDS a heredoc and exits 0** — two controls read as passes.
- 🔴🔥🔥 **The audit retention purge had NEVER run — 0 of 3,254,448 rows**: `clearLogs()` nulls two NOT NULL columns and its catch swallowed the throw. ⚠️ **I had recorded 34,681 — wrong by 94×.**
- 🔑🔥🔥🔥 **A SLOW INSTANCE IS NOT EVIDENCE ABOUT THE DATABASE** → [opcache-not-the-db](reference_slow-instance-was-opcache-not-the-database.md): same query **0.127ms in SQL, 6.31s over HTTP**. 🔑 **time the raw query FIRST.** 🔥 **DB size DOES slow writes — 1.94×, and it is the INDEXES** → [db-size-and-audit](reference_large-db-slows-writes-and-audit-is-the-bulk.md); ✅ **partition, not extract**.
- 🔴🔥🔥🔥 **A RUNNING SYNC IS INVISIBLE** · **`saveObjects()` 40× SLOWER PER ROW** (both register+schema → 263×) · chained `synchronization-run` nodes MULTIPLY.
- 🔑🔥🔥🔥 **A SLOW INSTANCE IS NOT EVIDENCE ABOUT THE DATABASE** — same query **0.127ms in SQL, 6.31s over HTTP**; the audit purge had NEVER run (0 of 3,254,448 rows). ⚠️🔥 **`docker exec` without `-i` DISCARDS a heredoc and exits 0.**
