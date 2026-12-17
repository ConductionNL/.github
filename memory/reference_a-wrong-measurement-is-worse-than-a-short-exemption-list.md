---
name: a-wrong-measurement-is-worse-than-a-short-exemption-list
description: ADR-114 told gates to measure an exemption rather than name apps; every reading of the measurement excused the wrong app
metadata:
  type: project
  node_type: memory
  hub: hub_gates-detection-logic
  visibility: public
---

ADR-114 Decision 7 says an exemption must be a **measurement, not a list**,
because a list of app names goes stale unnoticed (ADR-110 named planninq
Tier-0 while it shipped `pages: []`, and its exemption had quietly lapsed).

Good advice that did **not** survive contact with the Store exemption. Writing
it as code for gate-107, 2026-09-04, every reading of "the app's register
declares zero schemas" excused an app that must not be excused:

| reading | exempts |
|---|---|
| schemas in the FIRST register seed | keepiq, **larpinq** (10), **shillinq** (113) |
| schemas across ALL register seeds | keepiq, **zaakafhandelapp** (ships no seed; consumes 12 defined elsewhere) |
| schemas the MANIFEST references | keepiq, **openregister** (references none — it IS the register app) |

No reading isolates keepiq. gate-107 names it in a one-app set instead, and
ADR-114 now carries the table.

🔑 **A one-app list is checkable by hand in seconds; a wrong measurement fails
without anyone noticing** — the exact harm Decision 7 exists to prevent. When a
measurement and a short list disagree, prefer the one whose failure is VISIBLE.

🔑 Corollary for the fleet: schema ownership has at least four shapes (one
seed, many seeds, no seed + consumed from elsewhere, none at all). Any rule
keyed on "the app's schemas" needs to say which.

Related: [[the-schema-slug-is-not-the-seed-key]],
[[renaming-a-schema-slug-has-nine-hiding-places]].
