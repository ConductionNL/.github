---
name: idempotent-seeder-hides-a-property-rename
description: "A create-only idempotent seeder finds stale objects by key and skips them, so a property rename leaves every fixture orphaned while the seed prints success"
metadata:
  node_type: memory
  type: reference
  originSessionId: 3b741a08-1cd4-4bd4-95d4-c49a3a48f35e
  modified: 2026-08-15T09:37:48.976Z
  hub: hub_gates-tests-e2e-and-coverage
  visibility: public
---

An idempotent seeder that **finds by key and creates only when absent** reports
success on data it cannot read. After renaming the scoping property
`website` → `portal` in portaliq's register:

- `CmsReader` filtered on `portal`
- all 11 fixtures still carried `website`
- `upsert` matched each by `title`/`route`, found it, and **skipped**
- the script printed **"Seed complete."** over a portal serving nothing

🔴🔥🔥🔥 **"Found" is not "usable".** A create-only upsert conflates them, and
the skip path is the one that never gets tested.

🔑 **Assert the property the READER filters on**, not just the lookup key:

```sh
if [ "$1" != portal ] && ! scoped_to_portal "$1" "$existing"; then
    echo "seed: $1/$existing matches $2=$3 but carries no 'portal' ..." >&2
    return 1
fi
```

Prove the guard fires: strip `portal` from ONE fixture, run the seeder, watch it
exit 1; restore, watch it exit 0. Both directions, per
[[three-detectors-for-one-question]].

## OpenRegister specifics found while migrating

- ⚠️ **`PUT` MERGES, it does not replace.** Writing an object without `website`
  leaves `website` in place; there is no property removal through the object
  API. Both keys coexist after a rename.
- ⚠️ **A `PUT` missing REQUIRED fields silently does not apply** — it returns a
  body but the change is not persisted, and the response looks fine. Send the
  complete object.
- ⚠️ `?_limit=500` — an un-prefixed `limit` is a PROPERTY FILTER.

Confirms [[english-code-and-portaliq-owns-message-box]]: **a property
rename is a DATA MIGRATION**, and here the migration step did not exist.
Related: [[renaming-a-value-not-a-name]].
