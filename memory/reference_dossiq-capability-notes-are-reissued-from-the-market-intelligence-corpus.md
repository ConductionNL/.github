---
name: dossiq-capability-notes-are-reissued-from-the-market-intelligence-corpus
description: "In dossiq openspec/parity/capabilities.json the dossiqNote of a row is regenerated from the private market-intelligence corpus on every sync, so a fix must start there; only the hand-written note field survives a sync"
metadata:
  type: reference
  node_type: memory
  hub: hub_blast-radius
  harvested_from: 55a83829-5d57-4ef5-a70c-b3bf17e916df.md
  visibility: public
---

2026-10-02, removing stale `src/portal` citations after portaliq retired its React portal.

Chain: `ConductionNL/market-intelligence` (private, branch `development`) holds the overlay `procest/_round5/dossiq-source-read.json` (`ownColumn["<row>"].dossiqNote` and the rating). `procest/_round4/tools/corpus-rows.py` regenerates `procest/_round4/tools/corpus-rows.json`. dossiq's `scripts/sync-capability-comparison.mjs --corpus <that json>` re-issues `dossiqNote` into `openspec/parity/capabilities.json`; `--check` fails when dossiq is out of step.

So editing a `dossiqNote` in dossiq alone is overwritten on the next sync and fails `--check`. The `note` field is hand-written in dossiq and IS kept across syncs; `_rerated` entries are a dated log and stay as history. A move of a PENDING row is not logged by the sync script: add a `_rerated` entry and put the id in `RERATED_IDS` in `tests/vitest/capabilityComparison.spec.js`, or the chain test fails.

**How to apply:** fix order is market-intelligence PR first (run `corpus-rows.py`), then the dossiq PR from the regenerated json (sync, `--check`, json.tool, vitest). Merge in that order. A rating change needs live evidence and is Ruben's call.

Related: [[fleet-parity-doc-ledger]]

- 22 Sep 2026: the sync script rebuilt each row as `{key,name,name_nl}` plus ratings. A corpus re-issue therefore silently wiped all 371 `provider`/`feature` values and the `providers` dictionary, while still printing `re-issued 225 rows and 146 pending`. Fixed in dossiq#3109 with guard assertions. Any new field added to capability rows must be added to the sync script in the same PR.
- 28 Sep 2026: the own-column ratings were re-rated in `procest/_ledger/parity-ledger.html` through `apply-rerate-2026-09-28.py` (mi#191).
- `sync-capability-comparison.mjs` has no per-row option. It moves EVERY differing row, so it would have reverted a deliberate partial (12.23) back to yes. Workaround in dossiq#3170: run it against a corpus copy with that cell held, then fix the cell in market-intelligence (mi#194). Re-pin `AUDIT_TOTALS`/`CORRECTED_IDS` in the same PR.
- 12 Nov 2026 (dossiq #6070): row ids and texts are pinned by `src/data/capabilityComparison.corpus-ids.json` plus a vitest. A lane writes only authored fields (`built`, `plan`, `note`); new rows come from the corpus first.
