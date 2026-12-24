---
name: a-rename-must-reach-bare-identifier-keys
description: "Quoted-token renaming misses object keys written as bare identifiers — four distinct shapes, all of which fail silently rather than erroring"
metadata:
  node_type: memory
  type: reference
  originSessionId: f94c23e0-0538-41fe-9c72-076308ca19e6
  modified: 2026-08-16T00:54:11.590Z
  hub: hub_patterns-research-and-reasoning
  visibility: public
---

A value/slug rename that matches **quoted tokens** (`'gegrond'`, `"bezwaar"`)
cannot see a key written as a bare identifier. In one night this bit four
separate times in two apps, and **not one of them raised an error** — each
produced a lookup that quietly returned nothing.

| shape | example | what broke |
|---|---|---|
| display-label map | `gegrond: t('procest','Upheld')` | 64 keys / 17 components rendered a raw value or blank |
| transition map | `concept: ['final']` | `isTransitionAllowed('draft','final')` could not resolve its own start state |
| route-query prefix | `_gf_referentiecomponent` | `setFiltersFromQuery` restored `{}` — every facet filter silently lost |
| slug-keyed expectations | `bezwaar: '/apps/procest/bezwaren/{uuid}'` | spec asked for a slug the manifest had already renamed |

## Two traps inside the fix

**`\b` does not match after an underscore.** A word-boundary pass skips
`_gf_referentiecomponent` entirely — the prefix's `_` is a word character. Target
the prefixed form explicitly.

**A blanket bare-key rename breaks other things.** `advies: null` is a FORM
MODEL field; `advies` is a property name, not a value. Two rules that worked:

- *whole-enum rule* — rename the keys of an object literal only when EVERY key
  is a member of one enum (also the right rule for seed maps keyed by a value);
- *display-label rule* — rename a bare key only when its value is a `t()` call
  or a string literal. Form models (`null`, `[]`, `this.form.x`) never match.

## What is NOT a key

In `objectionProceeding: '/apps/procest/bezwaren/{uuid}'` the KEY is a slug and
moves; the VALUE is a published ROUTE and must not. A route resolves at request
time, so breaking one fails silently too.

🔑 After a rename, grep for bare `^\s*<oldValue>\s*:` as a separate pass. The
quoted-token count passing tells you nothing about the identifier positions.

Related: [[what-a-value-rename-must-never-touch]],
[[the-migration-tool-neutered-its-own-map]],
[[bare-schema-key-refs-survive-a-slug-rename]].
