---
name: a-mock-register-import-duplicates-every-schema-slug
description: "Importing dossiq_mock_register.json beside the real one gives every slug TWO schemas; OpenRegister rewrites a `$ref` slug to a numeric id and can pick the mock, so a reference picker silently offers placeholder rows"
metadata:
  node_type: memory
  type: reference
  originSessionId: c73df97d-c68f-41b8-aba4-2a7b1abbf00e
  modified: 2026-09-02T10:28:45.792Z
  hub: hub_patterns-openregister-and-ui
  visibility: public
---

**A mock register imported beside the real one duplicates the ENTIRE schema
set**, and nothing downstream tells you which copy it is using.

Measured on the `dossiq-proof` stack, 2026-09-02: every slug in register 18
existed twice — the configured low-id block and a contiguous high-id block
(278-352) from `lib/Settings/dossiq_mock_register.json`.

```
case|114,299     caseType|107,307     propertyDefinition|111,377   … ~75 more
```

## Why it bites, and how it looks

`$ref: "caseType"` in the source register is a SLUG. **OpenRegister rewrites it
to a numeric schema id on import**, and it picked the MOCK one:

```json
"caseType": { "$ref": 307, … }        ← source said "caseType"
```

So `CnFormDialog`'s reference picker offered the mock's three rows:

```
option "Voorbeeld Title 1"   ← Dutch for "Example". That is the tell.
option "Voorbeeld Title 2"
option "Voorbeeld Title 3"
```

The two `case` schemas also diverge in CONTENT: 114 was v1.11.0 with the new
`x-openregister-extends-form` block, 299 was v1.9.0 without it. Whichever the
slug resolved to decided whether a whole feature existed.

🔑 **`grep -rn "Voorbeeld Title" lib/ src/` finds it in one step.** I burned an
hour on three wrong theories first — `_limit: 20` truncation, a wrong URL
shape, a stale browser cache — because I kept reasoning about the picker
instead of asking where the STRING came from.

## Instruments that lied

- ⚠️ `select … where slug='case' limit 1` returned the copy I wanted and read
  as a green. With duplicates, `limit 1` is a coin toss. **Always
  `select id, version, … where slug=…` and look at the row count.**
- ⚠️ `select count(*) from oc_openregister_objects` returns **0** on
  OpenRegister 2.x — objects live in per-schema tables
  `oc_openregister_table_<registerId>_<schemaId>`. The empty legacy table reads
  exactly like an empty instance.
- ⚠️ The app's `case_type_schema` app-config pointed at the GOOD id (107) while
  the picker used 307. Config agreement is not resolution agreement.

## What is safe

CI is clean: `tests/e2e/ci-seed.sh` posts only `dossiq_register.json`, so a
throwaway CI instance has exactly one schema per slug. **Only long-lived local
stacks accumulate the duplication**, from a mock import or a repeated
non-forced repair step.

See also [[openregister-drops-undeclared-properties-on-save]] ·
[[renaming-a-schema-slug-has-nine-hiding-places]] ·
[[the-dev-container-runs-an-older-app-than-development]]
