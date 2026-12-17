---
name: a-tempo-work-attribute-can-be-overwritten-but-never-removed
description: Tempo accepts an attribute overwrite but silently ignores a request to clear one, so every account stamped on a worklog is permanent and mistakes can only be redirected
metadata:
  type: reference
  node_type: memory
  hub: hub_patterns-ci-gates-and-tooling
  visibility: public
---

🔴🔥 **A TEMPO WORK ATTRIBUTE IS A ONE-WAY WRITE.** Measured 2026-09-09:

| attempt | result |
|---|---|
| `PUT /worklogs/{id}` with `attributes: [{key, value}]` | sets it, every other field byte-identical |
| `PUT /worklogs/{id}` with `attributes: []` | **HTTP 200, changes nothing** |
| `PUT /worklogs/{id}/work-attribute-values` | 405, the sub-resource is read-only |
| `DELETE .../work-attribute-values/_Acount_` | 405 |

So a wrong account can only be **redirected** to another account, never removed.
Plan accordingly: the escape hatch is a non-billable internal account
(`INTERN-RD`, category type Intern) that demoted hours are pointed at, which
takes them out of every billable rollup without pretending they were cleared.

🔑 **THIS MAKES THE SELECTION RULE THE WHOLE GAME**, because you only get one
shot per worklog. Three defects, each caught in a dry run only because the run
printed a number I could check:

1. **Subtracting existing stamps from the target** made the planner see nothing
   left to do, select nothing, and propose demoting **all 525 stamped worklogs
   and 960.20 h**. An existing stamp is a CANDIDATE to keep or demote, never a
   fact that satisfies the target.
2. **Falling back to office hours when the evening was full** would have written
   154.62 h into the window the step exists to keep clear. A fallback that
   violates the invariant is worse than a failure.
3. **A per-month weekly cap does not cap a week that straddles two months**:
   2026-W31 collected 30 h from July and 17 more from August, landing at 47.46
   against a 30 cap the dry run reported as held.

🔑 **RANK THE CONSTRAINTS EXPLICITLY.** Enforcing the weekly cap strictly left
one month short of its invoiced total. The month total is money and
audit; the weekly cap is plausibility. Hard/soft, and print every breach.

⚠️ **Tempo also 403s `permission to log work on destination space`** for issues
in archived projects, and silently ignores `customerId` on account create AND
update. See a private note
for the sibling lesson about idempotency.
