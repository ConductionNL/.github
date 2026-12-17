---
name: parity-capabilities-json-link-screen-and-cell-conventions
description: "How rows in openspec/parity/capabilities.json link to changes, specs and boards, why competitor cells must be unknown, why a new row key must be added to the hydra schema first, and where dossiq differs (Oct 2026)"
metadata:
  type: reference
  node_type: memory
  hub: evergreen-refs
  harvested_from: 726ab783-c245-417f-a019-4e0b46e189f6.md
  harvest_run: 2026-11-30-0900
  visibility: public
---

From the 7-8 Oct 2026 spec and screens rounds:
- **Links:** an unbuilt row points at its change with `built.change` (`<change>` or `<repo>/<change>`); a built row uses `built.change` or `built.spec`; never-specified rows get `spec: "none"`. The 27 Sep pass often named the change only in `note`, so many "unspecified" rows already had a spec. launchpad, larpinq and keepiq use path form (`openspec/changes/...`); most repos use the bare name. Keep the file's form.
- **Screens:** `screen: {canvas: "5NkFW28vZUUij43xzxHg5a", board: "<BoardFileName>"}` or `board: null` with a reason.
- **Unrated competitor cells** must be `"unknown"`; the schema rejects `"unchecked"` (230 cells in 9 repos fixed 7 Oct).
- **Schema:** hydra's parity schema treats any unknown lowercase row key as a competitor cell, so adding top-level `screen` gave 175/180 `is not one of [...]` findings in stackiq/versioniq until hydra #743 declared it in `parity-verify/capabilities.schema.json`. `parity_verify` is a skill script, not CI, so nothing blocked. Add any new row field to that schema first.
- **dossiq differs:** screen lives in `built.screen` (the sync script drops other row keys); `tests/vitest/capabilityComparison.spec.js` pins row ids, `ROW_COUNT`, `AUDIT_TOTALS`, `RERATED_IDS`.
- **Writing:** load and dump with the file's indent (tabs mostly, planninq 2 spaces); a no-edit round trip must give an empty diff.

Related: a private note, [[dossiq-capability-notes-are-reissued-from-the-market-intelligence-corpus]]
