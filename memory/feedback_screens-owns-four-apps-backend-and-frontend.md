---
name: screens-owns-four-apps-backend-and-frontend
description: Ruben 4 Nov 2026: SIG focuses on openregister; screens has backend AND frontend freedom on dossiq, learniq, pipelinq and portaliq (lib/ included)
metadata:
  type: feedback
  node_type: memory
  hub: working-style
  visibility: public
---

Ruben, 4 Nov 2026 ~22:30: "lets contact sig, it should currently be focused on open register meaning that you should have backend and frontend freedom on dossiq, learniq, pipelinq and portaliq".

**Why:** the earlier split (screens = src/ and lib/Settings, SIG = all other lib/ PHP) made every redrawn-board feature wait on a SIG backend queue; SIG is now on openregister only.

**How to apply:** screens lanes build the backend for those four apps themselves (routes, controllers, services, permission checks, tests, check:strict). Openregister changes still go to SIG. Check for an open SIG PR on a lib/ file before editing it. Supersedes the src-only scope in [[pixel-perfect-order-dossiq-portaliq-pipelinq-learniq]] and the SIG/screens split in R20/LANE-COMMON.md.
