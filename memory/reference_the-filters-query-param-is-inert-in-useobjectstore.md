---
name: the-filters-query-param-is-inert-in-useobjectstore
description: "`_filters[field]` passed to useObjectStore.fetchCollection never filters: OpenRegister reads a BARE field name. 41 dossiq call sites were silently unfiltered, including 'My Tasks' returning every user's tasks."
metadata:
  node_type: memory
  type: reference
  originSessionId: ecc457a5-7782-4e05-93c5-01a7902a94e9
  modified: 2026-09-03T05:05:22.636Z
  hub: hub_patterns-openregister-and-ui
  visibility: public
---

🔴 **`'_filters[field]': value` IS NOT A FILTER.** `useObjectStore.fetchCollection`
passes its params straight through `buildQueryString` with no transformation, and
OpenRegister's object API reads a **bare field name**. Measured against the live
API 2026-09-02:

| request | result |
|---|---|
| `_filters[assignee]=rbac-editor` | 32 rows, every assignee |
| `assignee=rbac-editor` | **2 rows**, only that user |
| `_filters[caseType]=<uuid>` | 46 statusTypes, 6 matching |
| `caseType=<uuid>` | **6 statusTypes** |
| `_filters[isFinalStatus]=false` | 37 cases, closed included |
| `isFinalStatus=false` | **16 cases**, open only |

Booleans work bare (`isFinalStatus=false`). `case` is fine as an object key
despite being a reserved word.

## Why nobody noticed

**41 call sites in dossiq, none of which narrowed the result afterwards.**

- `MyTasksWidget` / `TaskRemindersWidget` fetched **every user's tasks**. On the
  dev instance admin owned 30 of 32, so it looked right. On a real team it shows
  other people's work under a heading that says "My".
- 25 `_filters[caseType]` sites: every case-type settings tab listed **every**
  case type's statuses, results, roles and document types.
- 9 `_filters[case]` sites: case-scoped reads returned every case's rows, and
  `bezwaar.js` takes `objections?.[0]` from that unfiltered list, so a case
  detail page could attribute **another case's objection** to the case on screen.

🔑 **The symptom is "too much data", never an error.** A widget that shows
plausible-looking rows is not evidence its filter ran. Check the `total` the API
returns against the number that should match. See
[[would-the-instrument-say-the-same-thing-if-it-were-broken]].

⚠️ **Grep the whole tree, not the file you were sent to.** I fixed 3 widgets,
then found 38 more sites in 19 files. Same lesson as
[[fixing-one-instance-of-a-defect-class]].

Fixed fleet-wide in dossiq on 2026-09-03 (PR #1676). If another app calls
`fetchCollection`, it very likely has the same idiom.
