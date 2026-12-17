---
name: playwright-matches-routes-newest-first
description: "page.route handlers are checked NEWEST FIRST, so a catch-all registered last swallows every specific route above it; the harness dialog opened and rendered with no fields"
metadata:
  node_type: memory
  type: reference
  originSessionId: 37aa3d96-2cb3-4d95-a929-9ec0a132d892
  modified: 2026-09-03T14:05:06.671Z
  hub: hub_tests-e2e-playwright
  visibility: public
---

`page.route()` handlers are matched in **reverse registration order**: the most
recently added matching handler wins.

So a stub helper written in the natural reading order

```js
await page.route('**/api/schemas/**', …)   // specific
await page.route('**/api/objects/**', …)
await page.route('**/openregister/**', …)  // catch-all, LAST
```

has the catch-all answering **everything**, including the two specific routes
above it.

**What it cost.** The catch-all returned `{results: []}` for the single-schema
fetch. The form dialog still opened, still rendered its Cancel/Create buttons,
and contained **no fields at all**. A dialog that opens and looks fine is a
convincing way to be wrong.

🔑 **Register broadest first, most specific last.**

⚠️ Second, independent trap in the same spec: my first version asserted
"at most one POST" and passed on **zero**, because it never submitted the form.
A spec that can pass on a component that did nothing is not testing it. Add a
**precondition test** that fails loudly when the surface is empty — this is the
same class as
[[a-worktree-that-never-checked-out-commits-deletions]] and the
harness prop-name mistake that made a tabs spec measure an empty bar.

🔑 Also: `/api/schemas/<slug>?register=…` is a **single-schema** fetch and the
store uses the parsed body AS the schema. Wrapping it in `{results: […]}`
returns 200 with a shape nothing can read.
