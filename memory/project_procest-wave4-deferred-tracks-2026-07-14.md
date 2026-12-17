---
name: procest-wave4-deferred-tracks-2026-07-14
description: "Wave-4 — cleared the deferred backlog: translation adapters in openconnector, WCAG anchored in nc-vue, field-encryption in OR, engines in procest. 12 PRs merged."
metadata:
  node_type: memory
  type: project
  originSessionId: ad29523e-cd5b-404e-8510-bb904a56590c
  hub: hub_programmes
  visibility: public
---

# Procest wave-4 — deferred backlog cleared (2026-07-14/15)

User `/goal`: "start and finish all of them; use other apps (openconnector) to TRANSLATE the default OR/ZGW APIs to other APIs, and make abstract things abstract (e.g. WCAG anchored in nc-vue)." Delivered every buildable deferred item from the workup (procest#199 §deferrals). Architectural theme held: **translation → openconnector, cross-cutting abstraction → nc-vue/OR, engines → procest, procest stays thin.**

## Merged (12 PRs, 10 tracks)
**openconnector (translation adapters — OR/ZGW → other standards):**
- iwmo-ijw-adapter **#169** — StUF iStandaarden social-domain (Wmo/Jw 303/321 + retour), XXE-hardened
- fsc-connectivity **#172** — Federatieve Service Connectiviteit (NLX successor) directory+call routing
- zgw-version-translation **#177** — 7 resource translators 1.0↔1.6 (delta VERIFIED-vs-ASSUMED from VNG CHANGELOG), next-gen stubbed 501
- dso-connector-adapter **#180** — DSO Omgevingsloket Verzoek→ns#Case handoff + outbound status
**nc-vue (abstraction):**
- wcag-a11y-anchor **#220** — `expectAccessible()` (WCAG 2.1 AA, Jest+Vitest) importable via `@conduction/nextcloud-vue/testing` + `check:a11y` lane; every app inherits it; axe-core devDep-only (proven absent from dist)
**openregister (data-platform primitive):**
- field-level-object-encryption **#417/#418** — `x-openregister-encrypted` flag; ICrypto reuse; decrypt STRICTLY after RBAC/writeOnly redaction (unauth never sees ciphertext/plaintext); encrypted-field filter → 400 fail-loud; idempotent `occ` migrate
**procest (engines + register adapters):**
- brk-woz-register-adapters **#216** — Kadaster BRK + WOZ Bevragen (WOZ waardeloket is web-only, no API — corrected)
- dmn-decision-tables **#217/#218** — SAFE bounded-FEEL engine (no php eval), UNIQUE/FIRST/COLLECT, wired into ActionHandlerRegistry (non-orphaned)
- cmmn-adaptive-case **#219** — plan-item state machine + sentries; BPMN-coexistent via `handlingModel`; end-to-end proven

## Not built (with reason — NOT silently dropped)
- **haven-helm-charts**: charts ALREADY EXIST + live. `Conduction/Nextcloud-base` is an operating GitOps/ArgoCD platform deploying this fleet for real municipalities. Built `HAVEN-COMPLIANCE.md`+openspec (helm lint clean, branch `wip/haven-helm-charts-docs` commit d52e913 in a worktree). 🔒 **Did NOT push** — that repo's CLAUDE.md (mirrored in cluster-infra/cluster-config): *"Push en álle cluster-mutaties doet een mens"*; `main` auto-syncs to live prod. Needs a HUMAN with push access. Do not override.
- **Omgevingsplan**: 2029 horizon, no stable API to build against.

## 🔥 Lessons
- **DSO was a live orphaned-capability + phantom-done**: STAM koppelvlak silently dropped every Verzoek; createZaak/StatusService had ZERO callers; spec marked REQ-DSO-020/040 "done" against the dead code. Same class keeps recurring fleet-wide.
- Sonnet agents corrected THREE wrong premises in my briefs (good — briefs said "verify against HEAD"): WOZ waardeloket has no API; openconnector has no `log|test|live` convention (it's `log|rest`); the "no Helm charts exist" premise was false. Trust HEAD over the brief.
- Every translation adapter honestly flagged the SAME real gap: production transport is **mTLS/client-cert** (GGk/VECOZO, FSC Outway/Inway, PKIoverheid), while the thin clients ship token/Bearer auth behind a provider seam — documented Open Question, not faked.
- **Diff-vs-pristine-baseline** is now the universal gate (base CI red from concurrent waves): same filter both sides, only NEW failures block. Field-encryption + all OR/procest agents used it.
- Session AND monthly-spend limits kill agents mid-run; worktrees survive → resume from dirty state. For the last mechanical mile (verify+PR+merge) it's cheaper to finish inline than resume a huge transcript.
- Docker Desktop can be down in WSL → start `nohup "/mnt/c/Program Files/Docker/Docker/Docker Desktop.exe" &`, ~5-15s. OR phpunit needs `-d memory_limit=4G`.

## Follow-ups filed (not built)
DMN-XML + CMMN-XML import; full graphical CMMN/DMN editors; BRK/WOZ VTH case-detail panel + municipal WOZ onboarding (OIN+PKIOverheid); FSC Outway/Inway + all adapters' mTLS provisioning; ZGW next-gen 2.0 when OAS stabilises; DSO certification track; field-encryption multi-key/non-scalar; DSO spec-maintenance (retire the orphaned REQ-DSO-020/040 "done" markers).
