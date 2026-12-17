---
name: specs-and-boards-fleet-first-then-build
description: "Ruben 30 Oct 2026 (dec 263): no building yet; specs + boards to 100% coverage for EVERY fleet app first, then build dossiq/pipelinq/portaliq, then shillinq/learniq/planninq"
metadata:
  type: feedback
  node_type: memory
  hub: working-style
  visibility: public
---

Ruben, 30 Oct 2026 (decision 263): "lets not do the building just yet, lets focus on specs and boards for now and lets also get them up for our other app, then loop back and build dossiq, pipelinq and portaliq. After those are done continue with shillinq, learniq and planniq."

**Why:** dossiq, pipelinq and portaliq reached ~100% spec/board/screens coverage on 30 Oct (coverage/REMEASURE-2026-10-30.md); Ruben wants the whole fleet at that level before build capacity goes in.

**How to apply:** order of work: (1) per fleet app: coverage audit (coverage/AUDIT-BRIEF.md) → spec lanes (Opus) + board lanes (Fable) + screens lane until 100%; (2) build dossiq, pipelinq, portaliq from their plans; (3) build shillinq, learniq, planninq. zaakafhandelapp stays out of scope. Supersedes [[full-focus-dossiq-no-fleet-lanes]]. Ledger: ~/memcap-work/build-all/coverage/.

- 31 Oct-1 Nov 2026 (decision 274): Ruben asked "How could we finish this without loading ram or cpu usage? could we just change the boards and write the specs without running any tests?" and said three other sessions had priority. Building paused. Only light lanes ran: spec text and boards only, no installs or suites, under nice/ionice.
- The 1 Nov read-only re-measure (`coverage/FLEET-REMEASURE-2026-11-01.md`, tool in `coverage/tools/v2/` that reads the recorded `built.requirement`) found boards at 100% in all 20 apps. The old per-app tools had flagged about 130 false gaps by matching words.
- Scope: the 21 core apps minus zaakafhandelapp.
