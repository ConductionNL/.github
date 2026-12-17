---
name: or-metadata-filters-must-be-nested-under-self
description: "OR findAll() metadata filters must be a NESTED @self array — bare 'owner' AND dotted '@self.owner' both degrade to a property filter and silently return zero rows"
metadata:
  node_type: memory
  type: reference
  originSessionId: c4ba9dbc-9433-4db6-8844-a3bd295e72c7
  modified: 2026-08-10T17:10:14.912Z
  hub: or-gotchas
  visibility: public
---

`ObjectService::findAll()` splits `filters` into **metadata filters** (the magic
table's `_`-prefixed columns) and **property filters** (matched against the
schema's own properties). A key that is not recognised as metadata becomes a
property filter — and a property the schema does not have matches NOTHING.

Measured on a live instance, admin owning exactly 2 dashboards:

| filter | rows |
|---|---|
| *(no owner filter)* | 2 |
| `'owner' => 'admin'` | **0** |
| `'@self.owner' => 'admin'` (dotted) | **0** |
| `'@self' => ['owner' => 'admin']` (nested) | **2** ✅ |
| `'@self' => ['owner' => 'nobody-xyz']` | **0** ← control |

🔑🔥 **Dotted `@self.owner` does NOT work in `filters`,** even though `@self.`-dotted
notation IS accepted for sort/facets. Only the nested array does. This is the trap:
the dotted form looks canonical and fails silently.

🔑 The last row is the control and it is mandatory — without it, "nested returns 2"
cannot be distinguished from "the filter was ignored, here is everything".

🔑 For a UUID list use the top-level config key **`ids`** (matches `_uuid` OR
`_slug` — `applyIdFilters()`), NOT `filters['uuid']`, which degrades the same way.

🔑 `limit`/`offset`/`sort` etc. ARE correct as top-level config keys
(`$config['limit']`); the underscore rule (`_limit`) applies to the HTTP query
string, not the PHP config. OR emits a `hint` in `@self` when it detects an
ignored filter that looks like a control param — read that hint, it is diagnostic.

**Consequence found 2026-08-02:** launchpad's `GET /apps/launchpad/api/manifest`
passed `'owner' => $userId` and therefore returned `pages: []` to *every* user
including the dashboards' owner. Fixed in launchpad PR #24. RBAC/multitenancy were
NOT involved — with no owner filter, `_rbac: true, _multitenancy: true` returned
both rows.

⚠️ **A unit test that doubles `ObjectService` cannot catch this** — the double
confirms the call shape you invented. Only a live call does. See
[[fixture-shaped-like-the-code-cannot-catch-shape-drift]].

## The same silent-zero, one level up: `register`/`schema` must live INSIDE `filters`

Measured 2026-08-10 (decidesk). `findAll()` reads the register and schema from
**`$config['filters']['register']` / `['schema']`** — a **top-level**
`['register' => …, 'schema' => …]` is silently ignored and the call returns
**`[]` without throwing**.

**Consequence:** decidesk's per-holder proxy cap counted its existing proxies
with the top-level shape, so the count was **always 0** and a 3rd proxy was
accepted at a cap of 2. A limit enforced against an empty list is not a limit.

🔑🔥 **`[]` is the return value for "you asked wrong" AND for "there are none."**
Any guard whose *safe* branch is the empty result will fail open forever.
~50 call sites across decidesk use the broken shape → **decidesk#448**.

⚠️ The unit test could not catch it: `ProxyVoteServiceTest`'s mock treated every
filter key as a row field, so **the working call and the production-`[]` call
were indistinguishable to it** — see the double-confirms-your-invented-shape note
above.

Related: [[or-objectservice-api]], [[or-saveobject-put-semantic-nulls-omitted]].
