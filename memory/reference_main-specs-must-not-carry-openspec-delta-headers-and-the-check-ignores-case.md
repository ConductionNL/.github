---
name: main-specs-must-not-carry-openspec-delta-headers-and-the-check-ignores-case
description: "openspec validate rejects ADDED/MODIFIED/REMOVED/RENAMED Requirements headers in openspec/specs main specs case-insensitively; hydra#712 cleaned seven repos and added a guard test"
metadata:
  type: reference
  node_type: memory
  hub: evergreen-refs
  harvested_from: 726ab783-c245-417f-a019-4e0b46e189f6.md
  harvest_run: 2026-11-30-0900
  visibility: public
---

hydra#712 (28-29 Sep 2026) removed delta headers from main specs in pipelinq, opencatalogi, openregister, shillinq, filinq, stackiq and nextcloud-vue: `## Removed requirements` fails like `## REMOVED Requirements`.
- Blocks folded into one `## Requirements`; placeholder blocks dropped; REMOVED tables kept under `## Change history`; duplicates dropped in favour of the main-section versions.
- A requirement without a scenario fails once it sits inside `## Requirements`.
- Guard test per repo (vitest `tests/vitest/openspecMainSpecDeltaHeaders.spec.js`, jest in openregister): `/^##\s+(ADDED|MODIFIED|REMOVED|RENAMED)\s+Requirements\b/i`.

Related: [[openspec-parses-only-the-first-requirements-section]], [[openspec-pass]]
