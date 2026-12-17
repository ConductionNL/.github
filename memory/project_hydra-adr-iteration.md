---
name: hydra-adr-iteration
description: ADR-004/005/008/015 evolved through pipeline testing — patterns extracted from 77 review findings across 5 PRs
originSessionId: 79339798-e2af-4873-9efa-226b663de827
metadata:
  type: project
  node_type: memory
  hub: hub_programmes
  visibility: public
---
ADRs are living documents that improve with each pipeline run. Key iteration cycle (2026-04-14):

1. Ran 118 reviews across 5 PRs, extracted 77 findings into categories
2. 56% of findings were pattern violations → created ADR-015 (common patterns)
3. Remaining 44%: broken logic (26%), spec deviation (16%), wrong patterns (18%), security (8%)
4. Each category led to specific ADR updates:
   - ADR-004: axios not fetch (CSRF), component import rules, @conduction/nextcloud-vue only
   - ADR-005: getUID not getDisplayName, no default credentials
   - ADR-008: smoke testing, task completeness verification
   - ADR-015: pre-commit verification checklist (15 grep-based checks)

**Why:** First pipeline run wasted $70 on reviews because the same patterns were caught and re-caught.
**How to apply:** After each batch of pipeline runs, analyze review findings for new recurring patterns and add them to the ADRs. The pre-commit checklist in ADR-015 is the primary mechanism.
