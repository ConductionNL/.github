---
name: openregister-like-operator-query-syntax
description: "OpenRegister object lists support a case-insensitive contains filter, `?prop[like]=term` (since #4430, Oct 2026); before it an unknown operator was silently read as IN and matched nothing"
metadata:
  type: reference
  node_type: memory
  hub: evergreen-refs
  harvested_from: a2e60d1a-3f96-4267-9c36-db609fd6c69e.md
  harvest_run: 2026-10-26-0903
  visibility: public
---

`GET /index.php/apps/openregister/api/objects/{register}/{schema}?{property}[like]={term}` (OpenRegister #4430, merged October 2026):
- Case-insensitive, matches anywhere in the value. Send the raw term URL-encoded; the server escapes `%`, `_`, `\`. Do not add your own `%`.
- Several terms: `?name[like][]=a&name[like][]=b` (any of them). Empty term adds no condition.
- Metadata: `?@self[name][like]=report`. Combines with other operators: `?name[like]=demo&name[ne]=X`.
- Use the bracket form: `?name_like=` also parses but splits snake_case property names, and DBAL-backed schemas read only brackets.
- Numbers, dates and JSON columns compare as text. Aggregation endpoints (`AggregationRunner`) do not accept `like`.
- Other operators used by header filters: `[gte]` / `[lte]` for ranges, plain value for exact.

Before #4430 an unknown operator was treated as `IN (...)`: the magic-table path returned 0 rows and the DBAL path returned all rows, with no error. nc-vue header filters use `[like]` for plain text columns (#1345, #1368).

Related: [[the-accepted-grammar-must-be-the-executable-one]]
