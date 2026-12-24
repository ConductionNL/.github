---
name: gate-102-manifest-l10n-coverage-reads-source-label-field-paths-as-copy
description: "check_manifest_l10n_coverage.py (gate 102) reported a toggle-table's `source.label: 'title'` as missing user-facing text, and still flags single-brace placeholders."
metadata:
  type: reference
  node_type: memory
  hub: hub_gates-detection-logic
  harvested_from: e7f5038b-4a0d-433d-b9dd-e4a887517d1d.md
  harvest_run: 2026-11-23-0900
  visibility: public
---

- shillinq's toggle-table widget names a field path in `source.label`; the gate read every `label` value as copy and failed with "no nl.json key: title".
- Fix in ConductionNL/.github PR #857: the checker no longer walks a `source` or `bind` block whose value is an object; a string `source` (URL prop) is still checked. Self-test `test_check_manifest_l10n_coverage.py` fails against the unpatched gate.
- Not fixed there: shillinq still fails gate 102 on `{accountName}`, `{description}`, `{invoiceNumber}`, because only `{{...}}` placeholders are skipped.
- Gate 102 lives in the .github hydra-gates package, not in hydra (hydra's run-hydra-gates.sh only delegates).
**How to apply:** before editing a manifest to silence gate 102, check whether the flagged string is a field path inside source/bind.
