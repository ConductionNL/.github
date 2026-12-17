---
name: a-spec-that-seeds-a-row-into-a-bounded-shared-list
description: "three dossiq e2e specs failed as \"the feature does not show my row\" when the row was simply off the end of a paginated or limited list already full of demo data"
metadata:
  node_type: memory
  type: reference
  originSessionId: 726ab783-c245-417f-a019-4e0b46e189f6
  modified: 2026-09-08T14:55:48.295Z
  hub: hub_tests-e2e-playwright
  visibility: public
---

🔴🔥**A SEEDED ROW THAT IS OFF THE END OF A BOUNDED LIST READS AS A BROKEN
FEATURE.** Three dossiq specs, three different mechanisms, one cause, all found
on 2026-09-08 and all initially diagnosed as application defects:

| spec | the bound | what filled it |
|---|---|---|
| `case-list-lenses` 281/300/320/334 | index paginates at 20 | `Showing 20 of 62`, `Page 1 of 4`, ordered by identifier ASC |
| `dashboard-tiles` My work | widget `limit: 10`, `dueDate asc` | **15 demo tasks due earlier** than the seeded one |
| a requester spec | list paginates 20, oldest first | the new case was on page 2 |

🔑 **The tell is a sibling test that passes.** In `case-list-lenses` the `Mine`
lenses passed while `All` and `Unclaimed` failed, and that reads as "the filter
is broken". It is the opposite: `Mine` **narrows** the result set enough that the
seeded row reaches page one. A filter that passes because it returns FEWER rows
is evidence for pagination, not against it.

## Why the dashboard one is not local noise

The 15 rows ahead of the seeded task were the app's **own demo dataset**
(`Toets aan subsidieplafond`, `Hoorgesprek met de ondernemer plannen`), not
residue from earlier runs. So a clean instance does not fix it: it fails
identically anywhere the demo data loads. Measured on the live instance: 18 open
tasks assigned to admin, 15 of them due before the seeded one, against a widget
that shows 10.

⚠️ Do not reach for "the shared instance is dirty" before checking whether the
seed ships with the app. The two look the same from the failure message.

## What to check before believing a "missing row" failure

```
# how many rows exist at all, and what is the list's bound?
curl .../api/objects/<register>/<schema>?_limit=1        → total
grep -n "limit\|order\|pageSize" src/manifest.json        → the widget's bound
```

If `total` exceeds the bound, the spec is asserting that its row wins a race
against everything already there, which it has no reason to win.

🔑 **The fix belongs in the spec, and backdating the seed is usually the wrong
one**, because the assertion often depends on the value being ordered on
(`dashboard-tiles` asserts the task reads `1 days remaining`, so it cannot be
moved earlier). Better shapes: run as a dedicated user so an `@me` filter
isolates the seed, or filter the list to the run prefix before asserting.

⚠️ This interacts with
[[the-e2e-suite-outgrew-its-own-global-timeout]]: every one of these
costs double on CI because `retries: 1`, and the suite already cannot finish
inside its own `globalTimeout`. A cluster of false failures does not just cost
diagnosis time, it eats the budget that other tests needed to run at all.

## 🔑 THE WIDER CLASS: A FIXTURE THAT DOES NOT GUARANTEE WHAT THE ASSERTION NEEDS

The bounded-list case above is one instance. On 2026-09-08 dossiq produced
**four**, and every one of them read as a broken feature:

| fixture | silently missing | how it presented |
|---|---|---|
| a seeded row vs a paginated/limited list | the row is on page 2+ | "the lens does not show my row" |
| `ensureCaseType` + 5 other sites adopting `caseTypes[0]` | `isDraft: false` | "this person has no cases" |
| `seedStateMachine`'s caseType | `processingDeadline` | `getByTestId('case-header-countdown')` finds nothing |
| `ensureCaseType` adopting a stranger | a type no teardown deletes | cross-worker deletion mid-test |

Two of these are the SAME schema default. Since #1918 `case.caseType` carries
`x-relation-filter: {isDraft: false}` while the `caseType` schema defaults
`isDraft` to **true**, so any fixture that creates or adopts a case type without
naming the flag produces a case with no usable type. Fixing the fixtures that
CREATE one (#1944) left six that ADOPT one untouched: `case-communication`,
`case-documents`, `case-detail-kpis-and-tabs`, `case-objects`, `case-parties`,
`case-task-pane`.

🔑 **The failure always blames the feature, never the fixture**, because the
assertion is the thing that speaks. `toBeVisible` on a missing element and
`toHaveCount(1)` receiving 0 look identical whether the feature is broken or the
precondition was never established.

🔑 **The diagnostic question**: *what does this assertion require that the
fixture does not promise?* Read the seed and the schema together, not the
component. In all four the answer was a schema default or a computed field the
seed never set: `deadline` is READ-ONLY and computed from
`startDate + caseType.processingDeadline`, so a case type with no term yields no
deadline and every deadline assertion fails on a working component.

⚠️ A spec written against a rig that HAS the property passes and proves nothing.
The demo seeds carry `processingDeadline`; CI skips the demo caseload entirely
(`ci-seed.sh` posts `skip-demo-data`), so the two rigs disagree in exactly the
place fixtures make assumptions. **Ask which rig a green result describes.**
