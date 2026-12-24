---
name: or-entity-missing-hydrate-silent-dataloss
description: "OR schema-versioning entities lacked hydrate() → Entity::__call threw, every write swallowed by try/catch → audit trail had 0 rows since the feature shipped"
metadata:
  node_type: memory
  type: reference
  originSessionId: a1ecb193-0805-4664-92de-b64c1078e13f
  hub: or-gotchas
  visibility: public
---

**NC `Entity::__call()` throws `"<method> does not exist"` for any method that isn't a registered getter/setter.** So a mapper calling `$entity->hydrate($data)` on an entity that never defined `hydrate()` throws at runtime — it does NOT silently no-op.

Found in openregister (fixed, or#368): `SchemaChangelogMapper`, `SchemaRunMapper`, `SchemaRunEntryMapper` all call `$entity->hydrate()` in `createFromArray()`, but `SchemaChangelog` / `SchemaRun` / `SchemaRunEntry` never defined it. Because the caller deliberately swallows the throwable ("changelog persistence must never break the update itself"), **every write failed silently** — `oc_openregister_schema_changelog` had **0 rows since the feature shipped**. The schema-change audit trail and migration-run tracking never recorded anything.

Two lessons that generalise:
1. **`catch (\Throwable) { log warning; return null; }` around persistence hides total feature failure.** A feature can be 100% broken while the app looks healthy. Grep for swallowed-persistence patterns and check the table actually has rows.
2. **An entity constructor's `addType(...)` comment saying "registers field types for hydration" does NOT mean `hydrate()` exists.** Verify with `grep -c "function hydrate"`.

Repo-wide detector (mapper calls hydrate on an entity that lacks it):
```bash
for f in lib/Db/*Mapper.php; do
  ent=$(grep -oP '(?<=new )\w+(?=\(\);)' "$f" | head -1)
  grep -q '\->hydrate(' "$f" && [ -f "lib/Db/$ent.php" ] && \
    ! grep -q "function hydrate" "lib/Db/$ent.php" && echo "BUG: $f -> $ent"
done
```

House convention for `hydrate()` is the **`lib/Db/SyncRecord.php`** loop form (`getJsonFields()`; empty json field → null; unknown keys ignored via try/catch), NOT the verbose per-field form in `View.php`.

Surfaced by the dev-log error monitor — see [[or-system-operation-context]] for the log-cleanup campaign that made such signals visible.
