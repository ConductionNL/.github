---
name: an-unreadable-amount-must-never-become-zero
description: "Five fleet defects on 19 Sep 2026 cast an unparseable money amount to 0.00 or summed floats; hold money in integer cents and return indeterminate, never zero"
metadata:
  type: reference
  node_type: memory
  hub: hub_patterns-openregister-and-ui
  harvested_from: 726ab783-c245-417f-a019-4e0b46e189f6.md
  harvest_run: 2026-11-30-0900
  visibility: public
---

- shillinq #1641: an unreadable request amount reported `open`, due 0.00.
- Float sums made 4.35 + 0.10 < 4.45, so a fully paid fee read as partly paid and dossiq's `UnpaidCaseGate` refused a citizen who had paid.
- Settling without an amount wrote a 0.00 counter-payment signed by a clerk.
- A contract roll-up counted an unpriceable case as zero and overstated remaining budget; portal checkout minted a 0.00 session from a cast.
- dossiq #2983: a malformed request was skipped, so the case fell through to `waived` and the gate opened; returning on the first interesting row made the result depend on row order.
- `TenantBillingService::aggregate()` invoiced an unpriceable event at zero while the payload builder guessed a different default.

**How to apply:** integer cents; return `indeterminate`/null, never 0; read the list whole with explicit precedence (outstanding > unreadable > paid).
