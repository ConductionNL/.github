---
name: what-a-value-rename-must-never-touch
description: "Five positions where a Dutch string is not vocabulary — statutory wire values, natural-language keyword lists, bilingual tolerance lists, hash seeds and regex literals"
metadata:
  node_type: memory
  type: reference
  originSessionId: f94c23e0-0538-41fe-9c72-076308ca19e6
  modified: 2026-08-15T22:44:39.071Z
  hub: hub_blast-radius
  visibility: public
---

A value-rename pass finds quoted Dutch strings. Most are vocabulary. These five
are **not**, and translating them ranges from breaking a feature silently to
changing every id a system has issued.

## 1. Statutory WIRE vocabulary — including internal copies

ZGW's `vertrouwelijkheidaanduiding` (`openbaar` … `zeer_geheim`) is Dutch by
statute and arrives over the network. The pass translated
`InformatieobjectAccessGuard`'s ordered copy of that list while
`LoadDefaultZgwMappings` kept the wire spelling — three tests broke, and in
production the clearance lookup would have returned a default rank.

Worse, in the mapping itself it rewrote **both sides**:
`'openbaar' => 'openbaar'` became `'public' => 'public'`, destroying the very
translation the mapping exists to perform.

🔑 **The rule is not "does it cross a wire" but "whose vocabulary is it".**
A standard's vocabulary stays in the standard's language, in the adapter AND in
every internal copy that has to match it.

## 2. Natural-language keyword lists

```php
private const SERIOUS_TRIGGERS = ['klacht', 'advocaat', 'media', 'rechtszaak'];
```

This scans **Dutch citizen messages** for **Dutch words**. `complaint` never
appears in Dutch text, so complaint detection stops — silently, and
half-translated, since the pass left `advocaat` and `media` alone. Nothing
errors; the feature just stops finding things.

## 3. Bilingual TOLERANCE lists

```php
'assets', 'asset', 'activa' => 'assets',   // siblings still accept vreemd-vermogen
```

A match arm that accepts both spellings so the code keeps reading rows the data
migration has not reached. Translating the Dutch entry produced
`'assets', 'asset', 'assets'` — a duplicate arm. **psalm caught it as a
ParadoxicalCondition**; nothing else would have.

Detector: two literals in one match arm / `in_array` haystack / `case` label
made identical by the rename. One hit across 139 changed files.

## 4. Hash seeds and other literals that are INPUT

```php
hash('sha256', 'rapport' . $seed)
```

Not vocabulary — input. Changing it changes every id ever produced.

## 5. Regex literals

`$this->expectExceptionMessageMatches('/1 mandaat/')` — a rename pattern cannot
reach inside a regex, so the source moves and the assertion does not. Expect
these as leftover failures rather than trying to automate them.

## Bonus: the test moves and its data does not

The bare pass covers PHP/JS but skips `.json`. So a test's expected schema key
was rewritten while the seed JSON kept the Dutch key, and a fixture's input
moved while the expected exception message did not. When a test fails after a
rename, check which SIDE moved before "fixing" the test.

Related: [[the-migration-tool-neutered-its-own-map]],
[[bare-schema-key-refs-survive-a-slug-rename]], [[dutch-english-vocabulary]].
