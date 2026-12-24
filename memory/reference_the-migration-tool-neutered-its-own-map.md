---
name: the-migration-tool-neutered-its-own-map
description: "A rename applier rewrote the rename map's own Dutch keys into English, leaving identity entries — the repair step then migrates nothing and reports success"
metadata:
  node_type: memory
  type: reference
  originSessionId: f94c23e0-0538-41fe-9c72-076308ca19e6
  modified: 2026-08-15T21:35:18.750Z
  hub: hub_blast-radius
  visibility: public
---

`rename-values.js` walks `lib/`, `src/`, `tests/`, `appinfo/` and rewrites
values. The migration's own map file lives in `lib/Repair/`. Its exclusion was:

```js
/lib\/Repair\/RenameDutch\w*Values\.php$/
```

`RenameDutchValueDecisions.php` ends in `ValueDecisions.php`, so it did **not**
match. The applier translated the map's own keys:

```php
'OP_KOERS' => 'ON_RATE',   // before
'ON_RATE'  => 'ON_RATE',   // after
```

**313 of 329 entries became identities.** The repair step would then rewrite
English to English, leave every stored Dutch row untranslated, and print
`"N row value(s) translated"` — a silent no-op wearing the costume of a
migration that ran. The same pattern also hit `RenameDutchColumnsMap.php`
(`'balans' => 'balance'` → `'balance' => 'balance'`), which the old pattern also
failed to match.

Nothing else could see it: the map is valid PHP, phpcs/phpstan/psalm are happy,
and every value test passes because the SCHEMA was translated correctly. Only an
assertion **on the map itself** catches it.

## The two guards now in place

1. Match the migration's files by PREFIX (`lib/Repair/RenameDutch[^/]*\.php$`),
   so a new collaborator alongside them is covered by default.
2. Content guard: a file declaring `VALUE_MAP|COLUMN_MAP|SLUG_MAP` **is** a map,
   whatever it is called — skip it.
3. `log()` every skipped file. A silent skip is indistinguishable from a file
   with nothing to change.

And in the app's test suite:

```php
self::assertNotSame($normalise($old), $normalise($new));  // no identity, no case-only
```

That test is what actually caught this. See
[[bare-schema-key-refs-survive-a-slug-rename]] for the sibling defect where the
rename tool missed a position instead of over-reaching into one.

⚠️ **A tool that edits code can edit ITSELF and its own configuration.** Before
running any codemod, ask which of its own files sit inside its walk path.

🔑 When scanning for this, prove the detector can fail first — a nested-quoting
mistake in the scanner reports 0 findings, which reads exactly like clean.
