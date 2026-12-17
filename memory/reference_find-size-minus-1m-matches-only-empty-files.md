---
name: find-size-minus-1m-matches-only-empty-files
description: "GNU find -size -1M rounds sizes UP to whole MiB, so it matches only 0-byte files; use -size -1024k"
metadata:
  node_type: memory
  type: reference
  originSessionId: 2c62981c-3408-4da8-8128-fafbfe6f8bdd
  modified: 2026-10-04T17:07:01.311Z
  hub: dev-environment
  visibility: public
---

GNU `find -size -1M` rounds every file size up to whole MiB before comparing, so "less than 1M" means "0 units", i.e. only empty files. On 2026-10-04 an archive list built with it before a 212-folder cleanup held 7,232 files totalling 0 bytes; the corrected `-size -1024k` list held 52,519 files, 576 MB, including 38 STATE.md ledgers. Deleting on the first list would have lost every ledger.

**How to apply:** for byte thresholds use `k` (or `c`) units: `-size -1024k`. Sanity-check any archive-before-delete list by its TOTAL BYTES, not its file count; a count looked plausible here, the byte sum (0) exposed it. Related: [[the-instrument-answers-about-something-adjacent]].
