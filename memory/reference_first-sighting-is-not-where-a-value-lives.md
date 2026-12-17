---
name: first-sighting-is-not-where-a-value-lives
description: "First sighting is not where a value lives"
metadata:
  type: reference
  node_type: memory
  hub: hub_blast-radius
  visibility: public
---
# First sighting is not where a value lives

**dossiq, 2026-09-19.** `check:schema-l10n` collects schema strings into a Map
keyed by the string VALUE, recording `where` as the first file it was seen in.
`--list` then prints that `where` as if it were the string's home.

`dossiq_mock_register.json` sorts first, so it was credited with **2543 of 3090
uncovered strings, 82%**, and looked like the whole problem. It was not: only
about 120 strings are unique to it.

🔑 **A DEDUPLICATED "FIRST SEEN" IS NOT AN OWNER.** Before acting on a
per-file breakdown from a deduplicating collector, ask whether the key is the
value or the location. Same family as
[subset-as-whole](reference_i-asked-for-a-subset-and-then-reasoned-about-the-whole.md).

## What it cost: it hid the real fix

100 shipped schema titles were Title Case while `l10n/en.json` already held the
same label in sentence case with an approved Dutch translation
(`Advice Date` / `Advice date` / `Datum advies`). Sentence casing is the house
style and costs no new translation. Measured with the mock file still counted
it gained **five** strings, because the mock's Title Case copies stayed alive
as freshly-unique entries:

```
3090 -> 3085   casing alone
3090 -> 2969   casing plus excluding the mock descriptor
```

A fix worth 121 looked worth 5.

## Two things worth keeping

🔴 **A `type: mock` DESCRIPTOR'S SCHEMAS ARE NEVER IMPORTED.**
`DemoDataService::objectsOnly()` does `unset($data['registers'],
$data['schemas'])` and the same under `components`, because `force: true` made
handing them to the importer destructive: it forked the schema set and
overwrote the live register's title. So their titles and descriptions cannot
appear on any instance. Key any exclusion on `x-openregister.type`, never on a
filename.

🔴 **A SCHEMA `title` IS INVISIBLE TO THE IMPORTER.** It sits outside
`properties`, `required` and `authorization`, the only content OpenRegister
compares, so changing one without moving `version` means the import silently
skips the schema on every instance that already has that version.
`SchemaVersionFloorTest` catches it and names each stale schema; bump, then run
`php tools/schema-version-digests.php`.

## And do not pin a version literal in a test

Two tests pinned an exact version (`expect(schema.version).toBe('2.34.0')`,
`expect(propertyDefinition.version).toBe('1.4.0')`). Both then failed for
reasons that had nothing to do with what they were testing, one on a library
release and one on a sentence-casing pass. Assert the FLOOR the behaviour needs
(`>= 1.4.0`, `vendored >= installed`) with a message naming what is missing.
