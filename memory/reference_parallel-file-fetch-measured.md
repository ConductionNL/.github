---
name: parallel-file-fetch-measured
description: "feature/111 parallel file fetch measured at 1.43x on the whole sync (43% of the file cost); the remaining bottleneck is the SERIAL save at ~220ms/file, and concurrency is PER OBJECT not across objects"
metadata:
  node_type: memory
  type: reference
  originSessionId: f99d909d-3dee-49ba-9cfc-922b431df8d3
  modified: 2026-08-14T22:03:09.952Z
  hub: evergreen-refs
  visibility: public
---

2026-08-15. Harness: `fleet-board/publiccode-benchmark/parallel-fetch-bench.mjs`
+ `filesrv-server.py` (local file server, configurable per-file latency).
5 objects x 8 attachments = 40 files of 200 KB, host latency 200 ms, 3 runs/arm.

| configuration | mean wall |
|---|---|
| no files | **7,507 ms** |
| 40 files, `maxConcurrentFetches=1` | **24,666 ms** |
| 40 files, `=8` | **17,256 ms** |

**1.43x on the whole sync; 7,410 ms saved = 43% of the file cost.** Predicted
8,000 ms serial latency → 1,000 ms parallel = 7,000 ms; observed 7,410 ms. Arms
never overlap across runs.

🔑🔥 **Files still MORE THAN DOUBLE the sync even parallelised** (7.5 s → 17.3 s).
Only ~1 s of the residual 9.7 s is transfer, so **~220 ms/file is SAVE cost** —
and saves are serial BY DESIGN (one Guzzle task queue, one DB connection,
single-threaded PHP). Raising the cap past that buys nothing. **The next win is
batching file saves, not more concurrency.**

## Traps this cost me

🔴🔥 **Concurrency is PER OBJECT** — `fetchObjectFilesConcurrently()`, "fetch one
object's files concurrently". With ONE attachment per object, peak in-flight is 1
whatever the cap says; my first run measured exactly that and read as
"parallelism is not implemented". Objects are still processed serially.

🔴🔥 **A zero-attachment baseline reported `filesAttached=40`.** Case ids were
`uuid5`-deterministic and **OpenRegister takes the source id verbatim as the
object id**, so every run resolved to objects already carrying the previous run's
files — creating a fresh register did NOT isolate it. Randomise the id namespace
per run; `served=0` is the check.

✅ **Two instruments, always**: peak in-flight observed BY THE FILE SERVER (direct
proof of parallelism) and files actually attached. Wall-clock alone moves for
unrelated reasons.

## `fetch_file` is NOT broken — I reported it as broken twice, wrongly

With real reachable URLs, UUID object ids and an allowed extension it attaches
40/40. Both earlier failures were my own test:
* object id `case-0` → `Invalid object ID format. Expected a valid UUID.`
* `.bin` → `is an executable file (.bin). Executable files are blocked` (a
  correct security control)

🔴🔥🔥 **The real defect: both failure modes logged `Successfully applied rule …
of type fetch_file`** while writing zero files, with normal `found/created`
counts. `processFetchFileRule()` catches its own failures by design, so **only
counting the files discriminates.**

Related: [[flow-sync-node-fans-out-per-item]] ·
[[bulk-save-was-40x-slower-than-single-save]]
