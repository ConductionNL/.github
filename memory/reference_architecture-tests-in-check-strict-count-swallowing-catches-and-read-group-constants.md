---
name: architecture-tests-in-check-strict-count-swallowing-catches-and-read-group-constants
description: "dossiq's check:strict has two architecture tests that fail on innocent code: ServiceCatchReturnsNullTest caps swallowing catches in lib/Service (251, only goes down) and AccessControlGroupsAreProvisionedTest treats any `*GROUP*` constant as a list of group ids."
metadata:
  type: reference
  node_type: memory
  hub: hub_gates-detection-logic
  harvested_from: e7f5038b-4a0d-433d-b9dd-e4a887517d1d.md
  harvest_run: 2026-11-23-0900
  visibility: public
---

Seen 2026-10-19 to 10-20 on dossiq lanes:
- Adding a service with a `catch` that returns empty/null tripped the cap (a "252nd swallowing catch against a ceiling of 251"). Do not allowlist: move the catch to the controller (returns 503) or use a call that does not throw (`SchemaMapper::findMultiple` behind a `container->has` guard).
- A constant named like a group map (`ROLE_GROUP_...`) made AccessControlGroupsAreProvisionedTest read "privacy" and "sociaal-domein" as groups to provision; rename it (`ROLE_PERMISSIONS`).
- Also: phpcs.xml scans only `lib`, so test files can be phpcs-dirty without failing; phpmd must be rerun with a fresh HOME when the ~/.pdepend cache is suspected; CaseLifecycleService hit phpmd complexity 55 vs 50, fixed by moving logic into DeadlinePauseService.
**Why:** each cost a full check:strict cycle (one run takes long and the heavy.sh queue is saturated).
**How to apply:** before a service change, grep `catch` returning null/empty in the new code and avoid `*GROUP*` constant names for non-group maps.
