---
name: openregister-limit-meant-three-different-things
description: "OpenRegister's `_limit` answered differently on each of its three read paths — 0 meant no rows, one row, or 200 rows — and a non-numeric value became LIMIT 0, so a typo returned a confidently empty list with HTTP 200"
metadata:
  node_type: memory
  type: reference
  originSessionId: 347b8ce1-1304-41d8-b815-ced0c4a86f62
  modified: 2026-08-27T00:01:00.056Z
  hub: hub_patterns-openregister-and-ui
  visibility: public
---

**2026-08-26/27, openregister.** `_limit` reached the query builders raw, and the three read paths disagreed:

| `_limit` | single-schema (`MagicSearchHandler`) | cross-schema UNION (`MagicMapper`) | external DB (`DbalObjectSourceProvider`) |
|---|---|---|---|
| absent | **unlimited** | 100 | 200 |
| `0` | **0 rows** (`LIMIT 0`) | **1 row** (`max(1, …)`) | 200 |
| `5000` | 5000 | **1000**, silently | **1000**, silently |
| `abc` | **0 rows** | 1 row | 200 |

Every bold cell is a caller who asked for something and got something else, HTTP 200, no indication.

🔑 **`(int)"abc"` is `0` in PHP, and `0` became `LIMIT 0`.** A typo in a query string returned a confidently EMPTY list. That is the sharpest one: an empty result reads as "no records match", not "your parameter was junk".

🔑 **An ABSENT `_limit` was unbounded on the canonical path.** `setMaxResults(null)` is documented by Doctrine as "retrieve all results", and nothing injected a default. `ObjectsController`'s `?? 20` only shapes the pagination METADATA — it never reaches the query. So the documented "default: 20" had never been the number of rows returned.

## Fixed in openregister#2885

`Support\QueryLimit::normalise()` is now the single answer: `false`, `null`, `0`, `all`, `unlimited`, `none`, empty, negative, or non-numeric → **unlimited**; a positive number → that many rows. Documented in `docs/api/objects.md` and specified in `openspec/specs/objects-crud`.

⚠️ **The hard cap was DELIBERATE and was kept.** `objects-crud` required it, added by the archived `clamp-list-limit-and-optional-count` change so a client "SHALL NOT cause the server to load an arbitrarily large result set". The first implementation removed it; that reversed a considered protection. Final shape: an oversized NUMBER is still clamped (a caller who has not thought about it), an EXPLICIT `_limit=false` is honoured (a caller who has). **When a change contradicts a spec requirement, amend the spec deliberately — do not let the code silently win.**

## Still open (openregister#2887)

The clamp the spec requires has never applied to the canonical single-schema path — the one the fleet's apps use. Adding it would REDUCE what existing callers receive, silently, so it needs a decision rather than a drive-by fix.

## Why this mattered to the apps

Fleet tiles fetched `_limit: 500` / `_limit: 200` and filtered client-side, presenting the count as a total — see [[client-side-filter-over-server-paged-data]]. The platform-level fix is to ask for everything explicitly, or better, to aggregate server-side (`metric: 'count' | 'avg'`) and never materialise the rows at all.

Related: [[a-bare-control-param-is-a-property-filter]] (a bare `limit=` is a PROPERTY filter, not a control param — a different bug in the same family).
