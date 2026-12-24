---
name: fleet-review-2026-07-07
description: "2026-07-07 fleet code/ADR/feature review — 58 OpenSpec changes across 22 apps, hydra ADR-053..056, 2 gate-fix changes; report in apps-extra/FLEET-REVIEW-2026-07-07.md"
metadata:
  node_type: memory
  type: project
  originSessionId: 6868d2a4-2c24-4b3d-8cc4-ca4d409bca54
  hub: hub_history
  visibility: public
---

# Fleet code/ADR/feature review 2026-07-07

All 23 non-OpenRegister apps reviewed (23 sonnet agents, one per app, artifacts written directly). Report + full artifact index: `apps-extra/FLEET-REVIEW-2026-07-07.md`. All artifacts UNCOMMITTED in each app's working tree.

## Top severity (fix-first)
- shillinq: 48 legacy-dialect notification rules in register.d/ never dispatch (CRITICAL)
- hermiq: marketplace approve/publish no action-auth — dangerous skills activatable (CRITICAL)
- decidesk: proxy-vote register/suspend/revoke IDOR (CRITICAL)
- docudesk: routed method doesn't exist → live 500 (CRITICAL)
- procest webhook fail-open · scholiq cross-tenant IDOR ×4 · softwarecatalog _rbac:false IDOR · opencatalogi listings mass-assignment · portaliq NC-instance-secret JWT + no revocation · nldesign CSS smuggling · openbuild CSRF-on-PAT-export · larpingapp PDF admin-only vs spec (all HIGH)

## Hydra artifacts written (uncommitted, hydra/openspec/)
- ADR-053 semantic color tokens (valueColor enum + CnStatusBadge + useChartColors + gate-22 hex rejection)
- ADR-054 public surface hardening (rate limits on PublicPage, no NoCSRFRequired on writes, fail-closed webhook secrets, dedicated signing secrets + revocable sessions, metrics admin-only)
- ADR-055 authorization gate extensions (foreign-actor-create, write-path-symmetry, spec-text semantic-auth, semantic-auth hard-fail, TenantScopedObjectService + x-openregister-validation OR asks, rbac-bypass-inventory)
- ADR-056 spec canonical home & status truth (default branch only home; provenance gate — financeq had 7/21 spec branches with "Shillinq" template leakage; anchored status claims; phantom-reference check)
- changes: fix-notification-dialect-gate-registerd-blindspot (gate-18 never scans register.d/ — how shillinq's 48 rules passed), add-menu-pipeline-dedup-gate (5 apps hand-roll ADR-044 pipeline: larpingapp/docudesk/openbuild/doriath/hrmq; ADR-044's shipped list wrong)

## Gotchas learned
- Fleet-review subagents sometimes delegate-and-stop instead of working — nudge via SendMessage "do it YOURSELF"; uncontrollable children may double-write change dirs (deduped: opencatalogi, openbuild, financeq).
- purchaseq + financeq are pre-implementation; specs live only on unmerged spec/* branches (superseded monolithic format).
- pipelinq delta write-only bug FIXED (#345) — memory corrected.
- Concurrent session did the [[openregister-review-2026-07-07]] (12 changes); its 4 security-critical claims independently verified CONFIRMED; its change dirs lacked .openspec.yaml.

## Next steps
- Commit/PR the artifacts per app (feature branches from development).
- Implement hydra gate changes; accept/decide ADR-053..056.
- nc-vue asks: useChartColors, semantic valueColor, @now query sentinel, chart terms bucket.
