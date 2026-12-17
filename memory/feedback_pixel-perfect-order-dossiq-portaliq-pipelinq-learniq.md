---
name: pixel-perfect-order-dossiq-portaliq-pipelinq-learniq
description: Ruben 1 Nov 2026: make the apps pixel perfect against their boards; since 3 Nov 17:30 the order is dossiq (primary) THEN learniq, portaliq and pipelinq after; coordinate memory/agents with the SIG session
metadata:
  type: feedback
  node_type: memory
  hub: working-style
  visibility: public
---

Ruben, 1 Nov 2026 ~10:35: "continue working on making all of the apps pixel perfect in order of dossiq, portaliq, pipelinq, learninq. Stay in touch with the sig agent about resource usage and preventing memory overflows."

**Why:** board matching (screens round6) is the goal; building toward the boards is back on for these four apps, after the 31 Oct pause for decision 263 (see [[specs-and-boards-fleet-first-then-build]]). The 1 Nov WSL out-of-memory crash ([[forty-agents-across-sessions-crashed-wsl-out-of-memory]]) is why resources must be agreed with the other sessions.

**3 Nov 2026 ~17:30, Ruben:** "keep focus on finishing dossiq as a primary but lets do learniq next (instead of portaliq and pipelinq that we were working on)". So the order is now **dossiq, then learniq**; portaliq and pipelinq lanes stop being started (finish what is in flight, land it, then no new ones).

**How to apply:**
- Order: dossiq first, then learniq (3 Nov); portaliq and pipelinq after that (was dossiq, portaliq, pipelinq, learniq). Portaliq and learniq need measurement specs first (sets PT-L*, LQ-L*; seed from COMPDIFF/runs/r25-fleet/specs.tsv).
- Agreement with the SIG coordinator (1 Nov; Ruben told SIG it has RESOURCE PRIORITY and both together must never crash WSL): hard total 20 agents across both sessions, SIG up to 12, screens up to 8 and screens yields slots when SIG asks; under 5 GB MemAvailable nobody starts a heavy job or agent, under 3 GB the newest burst sheds first; message each other on bursts and on count changes >3; heavy jobs only at MemAvailable >= 6 GB and load < 60 (raised from 40 on 1 Nov 12:00; memory is the real guard), test runners --maxWorkers=1-2, webpack NODE_OPTIONS=--max-old-space-size=2048; ping before a burst of lanes. SIG lanes stay on lib/ PHP; screens owns src/ and lib/Settings/** (example sets, register.d, *_register.json) in dossiq/pipelinq/portaliq/learniq.
