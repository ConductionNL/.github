---
name: gate-23-exceptions-are-adrs-that-name-their-rules
description: "Hydra gate 23 (or-abstraction) accepts an exception only as an ADR that declares which rule numbers it covers and a sunset; suppression is per rule, and rules 4 and 5 match on file name"
metadata:
  type: reference
  node_type: memory
  hub: hub_gates-detection-logic
  harvested_from: 726ab783-c245-417f-a019-4e0b46e189f6.md
  harvest_run: 2026-11-30-0900
  visibility: public
---

- Before 11 Sep 2026, `_cap_suppressed` was called only in the rule-7 loop, so rules 2 to 6 had no exception path. The block date is a hardcoded `BLOCK_AFTER_EPOCH` (2026-10-03), overridable only by an env var nothing passes; Ruben kept the date and asked for an exception path.
- ConductionNL/.github#755: every suppression prints with its file and ADR; a file calling `AuditTrailMapper` counts as compliant; an ADR without a sunset does not silently pass.
- Flaw after #755: suppression was per file, so the tenant-rule ADR also hid `TenantAuditTrailService`'s rule-7 `search_path` finding (evidence for dossiq#2470).
- .github#759 (12 Sep 2026): `_cap_suppressed <path> <rule-key>`. An ADR declares e.g. `Gate 23 rules: 4` (dossiq ADR-004) or rule 5 (ADR-005).
- Rules 4 and 5 match on file NAME, so a rename clears them without changing anything.

**How to apply:** write gate-23 exceptions as ADRs naming their rules and sunset; check a falling count against the diff for renames.

Related: [[gate-23-audit-trail-check-fails-at-random-under-pipefail]]
