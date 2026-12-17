---
name: a-count-after-reading-another-schema-counts-the-wrong-one
description: OpenRegister ObjectService::count() honours the register/schema CONTEXT, not the ids in its own filters, and findAll() overwrites that context — so a count issued after reading another schema silently answers 0.
metadata:
  type: reference
  node_type: memory
  hub: or-gotchas
  visibility: public
---

🔴 **`ObjectService::count()` COUNTS IN THE CONTEXT, NOT IN ITS FILTERS.** It
passes `schema: $this->currentSchema, register: $this->currentRegister` to
`countAll()`. **`findAll()` SETS that context as a side effect.** So a count
issued after reading a different schema counts in the wrong table and answers 0.

Measured on dossiq 2026-09-03:

```
task count, clean                  -> 23
task count AFTER findAll on cases  ->  0   <-- silent
task count after setSchema('173')  -> 23
```

🔑 **Set the context immediately before every count**, even when the ids are also
in the filters:

```php
$objectService->setRegister($registerId);
$objectService->setSchema($schemaId);
$n = $objectService->count(['filters' => ['register'=>$r,'schema'=>$s] + $fieldFilters]);
```

## The filter grammar, measured

- ⚠️ **Booleans must be `0`/`1`.** A PHP `false` throws on PostgreSQL
  ("An exception occurred while executing a query").
- Nested operators work: `['deadline' => ['lt' => '2026-09-03']]`.
- `findAll()` returns **no `total`** key, so counting rows needs a real limit;
  prefer `count()` for counts.
- ⚠️ `count()` with ONLY register+schema and no field filter returned **7531**
  (the whole instance) against a register holding 37. Always include a field
  filter, or trust it only with the context set.

## Why it hid

Every consumer wrapped the call in `catch { return 0; }`. A zero is
indistinguishable from "no data", so the endpoint looked empty rather than
broken. See [[would-the-instrument-say-the-same-thing-if-it-were-broken]] and
[[the-filters-query-param-is-inert-in-useobjectstore]] — same family: the query
ran, returned something plausible, and was wrong.
