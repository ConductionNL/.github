---
name: or-object-create-runs-301-queries
description: OpenRegister's ObjectsController::create logs "executed 301 queries" for ONE object — e2e fixture creation is the hidden cost that makes suites look flaky
metadata:
  type: reference
  node_type: memory
  hub: or-gotchas
  visibility: public
---

# One OpenRegister object create = 301 SQL queries

2026-08-19, decidesk. While diagnosing an e2e spec that sat on test 1
of 10 for ~39 minutes (with a 35s per-test timeout), `nextcloud.log`
showed:

    Controller OCA\OpenRegister\Controller\ObjectsController::create
    executed 301 queries.

…with `conduction-postgres` at ~90% CPU. A spec that creates three
fixtures (meeting + decision + toezegging) therefore issues ~900
queries before it renders anything.

**Why it matters:** e2e specs that build their own fixtures are far more
expensive than they look, and the cost lands as *timeouts* — which read
as flaky UI, not as a backend problem. Combine with
[[facet-composition-multiplies-page-queries]] (16–18 widget queries per
detail page) and a heavy spec can exceed any sane budget.

**Practical rules:**
- Prefer READ-ONLY e2e against seeded data when the question is "does
  this render?"; reserve fixture-creating specs for write flows.
- When a spec stalls, read `nextcloud.log` for the per-request query
  count before blaming the frontend or the test.
- The query count is an OpenRegister-side optimisation target
  (N+1 on relations/facets is the likely shape) — worth its own ticket.

⚠️ Also: this dev box is SHARED between programmes — an `lpe2e-nc`
container running another app's e2e was competing for CPU at the same
time. Check `docker stats` before trusting any local timing.
