---
name: fleet-sweep-4dim-2026-07-07
description: "2026-07-07 four-dimension fleet sweep (perf/bundle, test-reality, a11y, i18n) — ~56 OpenSpec changes across 19 apps + nc-vue, hydra ADR-057..061; report apps-extra/FLEET-SWEEP-4DIM-2026-07-07.md"
metadata:
  node_type: memory
  type: project
  originSessionId: 6868d2a4-2c24-4b3d-8cc4-ca4d409bca54
  hub: hub_programmes
  visibility: public
---

# Fleet 4-dimension sweep 2026-07-07

Follow-up to [[fleet-review-2026-07-07]]. Swept the 4 dims the code review skipped: performance/bundle, test/e2e reality, accessibility, i18n. 19 app agents + 1 nc-vue bundle agent. ~56 changes, all UNCOMMITTED in each app's openspec/changes/. Report: apps-extra/FLEET-SWEEP-4DIM-2026-07-07.md.

## 5 company ADRs written (hydra/openspec/architecture/, uncommitted)
- ADR-057 i18n locale-parity + Dutch-key hygiene (BIGGEST finding: checkers validate en not nl; docudesk 56% nl-missing, hermiq 93% English-only, hrmq no l10n dir; decidesk+openbuild have check-l10n-parity.js UNWIRED)
- ADR-058 bounded object queries (OR findAll/searchObjects no-limit = no LIMIT clause footgun; decidesk reloads whole audit-chain per write; swc 25/29 unbounded. FIX: OR safe-default page size = one-line class-killer)
- ADR-059 keyboard operability for custom controls (nc-vue components clean fleet-wide; all fails = bespoke mouse-only: procest kanban drag, div@click, icon buttons no aria-label; extend ADR-004 to vanilla-JS/React)
- ADR-060 test-reality/phantom-green (security controllers zero tests; unit bypasses middleware; blanket willReturn mocks; status:Implemented for nonexistent code — larpingapp pdf)
- ADR-061 frontend bundle/boot (nc-vue sideEffects:true + barrel defeats tree-shaking = ROOT; shillinq 1MB manifest per boot; no markRaw; prod source-map ~17 apps; dead deps)

## Top-3 highest-leverage next actions
1. OR safe-default limit (ADR-058) — bounds every unbounded scan at source.
2. nc-vue sideEffects:false + subpath exports (ADR-061; change bundle-tree-shaking-and-code-splitting authored) — shrinks every bundle.
3. Wire l10n-parity + built-but-unwired scripts into CI (ADR-057/060).

## Run gotchas
- Session usage limit (resets 08:30) killed 5 agents mid-run but AFTER writes landed — verify artifacts on disk, don't assume failure=no-output. zaakafhandelapp needed 1 .openspec.yaml added; doriath had 1 empty shell removed.
- Sub-agents still sometimes delegate-and-stop; brief says "do it YOURSELF" — mostly held this round.
- nc-vue HAS openspec/ dir (changes written there fine).

## Confirmed recurring fleet patterns (evidence for the gates)
- i18n nl-parity gap: docudesk/procest/openbuild/hermiq/hrmq/decidesk/pipelinq/nldesign
- unbounded findAll: decidesk/swc/procest/hermiq/pipelinq/docudesk/larpingapp/launchpad
- keyboard a11y bespoke controls: procest/opencatalogi/docudesk/pipelinq/openbuild/openconnector/nldesign/portaliq/doriath/planix
- security controller zero-tests: hermiq/decidesk/openconnector/docudesk/shillinq/portaliq/pipelinq
- Dutch-as-t()-key: pipelinq/procest/docudesk/hrmq
