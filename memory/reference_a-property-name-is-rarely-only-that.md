---
name: a-property-name-is-rarely-only-that
description: "Renaming a schema property safely means refusing every name that is also a slug, a method, an enum value, a config key, a CSV header, a facet dimension or a wire field — the guards that survived tranche 2"
metadata:
  node_type: memory
  type: reference
  originSessionId: f94c23e0-0538-41fe-9c72-076308ca19e6
  modified: 2026-08-14T19:28:01.723Z
  hub: hub_blast-radius
  visibility: public
---

Tranche 2 of the Dutch→English programme renamed **327 property names across five
apps**. Every defect came from the same mistake: **treating a name as a property
when it was also something else.** These are the guards that resulted, each one
paid for by a failing test.

## Refuse before renaming

| the name is also… | why a rename breaks it | how to detect |
|---|---|---|
| **a schema slug** | `'organisatie'` in PHP is `schema: 'organisatie'` in one place and a property key in another — softwarecatalog had **107** of them | collect `"slug": "…"` from the registers |
| **a method** | the tool renames CALLS (`->name(`) but not the DECLARATION → *"Call to undefined method"* | grep `function name(` across `lib/` |
| **an enum / lifecycle / role VALUE** | rows carry `status='actief'`; `portefeuillehouder` is a notification AUDIENCE. Renaming changes DATA | count `: "name"` occurrences in the registers |
| **a stored config key** | `zgw_mapping_zaak`, `oc_preferences` `functie` — renaming the read orphans what is stored | — |
| **a CSV header** | `REQUIRED_COLUMNS` is the header of a file a user uploads | — |
| **a facet dimension** | the four dimensions are the endpoint's query params AND response keys; they move as a SET or not at all | — |
| **a published wire field** | StUF `<zkn:omschrijving/>`, `getElementsByTagName('referentienummer')`, SBR/ACM taxonomies, VNG/DSO fields | exclude the adapter directory by path |
| **the target already in that schema** | a merge of two columns | scope the check per `properties` block, **not** per file |

🔑 **Scope the collision check by SCHEMA, not by file.** One register file holds
many schemas, each with its own shard table; per-file refused three safe renames.

## The rename must be POSITION-AWARE, not a word boundary

`regeling` appears **56 times** in decidesk and is a property definition **twice**
— the rest is Dutch prose in `description` fields and seed values.

- **JSON**: a quoted KEY only. Plus `required` arrays (structural) and reference
  keys (`objectDescriptionField`, `objectSummaryField`, `field`, `property`, and
  a `title` that is *exactly* the old name — an echoed label). A quoted VALUE is
  ambiguous → **report, never rewrite**.
- **PHP/JS**: a quoted string equal to the name, `->name`, `.name`, `name:`,
  `$name`. Nothing else.

## Three shapes that keep escaping

1. 🔴 **SHORTHAND has no colon.** `{ postcode, huisnummer }`, `{ verplicht }`,
   `push({ moduleUuid, standaardGemma })`, a destructured parameter
   `({ gebruiken })`, `const versie` posted as `{ versie }` — **the variable name
   IS the key.** Five separate incidents. A key-rewriter matching `name:` cannot
   see any of them.
2. 🔴 **Dual-spelling fallbacks collapse into `X ?? X`.**
   `$payload['poIds'] ?? $payload['po_ids']`,
   `$zioData['zaak'] ?? ($zioData['case'] ?? '')` — note the PARENTHESES — and JS
   optional chaining `bucket?.restant_verplicht ?? bucket?.verplicht`. psalm calls
   it `ParadoxicalCondition`; the effect is that the old spelling silently stops
   being accepted.
3. 🔴 **The migration map is a `.php` file under `lib/`.** Running the applier
   twice rewrote its own LEFT-hand side: `'afkorting' => 'abbreviation'` became
   `'abbreviation' => 'abbreviation'`, destroying the only record of the old
   column name. **Exclude the map and its test.**

## Drafting the map

Generate, do not hand-write. Split into **resolved** (every token of the RESULT is
provably English), **partial**, **unknown**, **refused** — 179 names became 28 to
read. ⚠️ Apply a known translation **whenever one exists**; do not gate it on the
Dutch wordlist. `aangezocht` is a participle the wordlist lacks, so gating left it
untranslated inside an otherwise-English name and still called it resolved.

See [[rename-crossing-boundaries]] and
[[three-detectors-for-one-question]].
