---
name: a-profile-descriptor-must-not-declare-its-register
description: An OpenRegister descriptor that declares an existing register re-points its application and hydrates over its authorization baseline; per-object @self avoids that.
metadata:
  node_type: memory
  type: reference
  originSessionId: 24a9e268-e1c2-4c5d-90e6-ac14b5b127bc
  modified: 2026-08-30T21:20:52.410Z
  hub: or-gotchas
  visibility: public
---

`ImportHandler::importRegister()` calls **`setApplication($appId)`
unconditionally** when it updates an existing register. So any descriptor that
declares `components.registers.<existing-slug>` and imports under its own config
id (the `.mock` / `.demo` / `.profile.<id>` convention) will:

1. re-point the register's `application` at that config id, and
2. `hydrate()` over the register row, so a thinner declaration can drop the
   **`authorization` baseline** — the block that stops any authenticated user
   rewriting another body's objects.

🔑 **The way out: declare NO registers, and put `@self` on every object.**

```json
"@self": { "configuration": "decidiq", "register": "decidiq", "schema": "goal" }
```

`importSeedDataObjects()` resolves register and schema per object — but ONLY
when `@self.configuration` is also present; `@self.register`/`@self.schema`
alone are ignored. All three are required, not decorative.

**Verified on a live instance (2026-08-30):** importing this shape landed the
objects and left `application=decidiq`, the version and the authorization hash
**byte-identical**. Import is idempotent by slug, so a repeat adds nothing.

⚠️ **Put such descriptors in a SUBDIRECTORY.** `RegisterDescriptorService` scans
`lib/Settings/*.json` **non-recursively** and indexes by declared register slug,
returning the FIRST match. Four profiles in `lib/Settings` would collide with
each other and with the app's own register, so
`occ openregister:descriptors:list` would describe an arbitrary profile as the
app's register. decidiq keeps them in `lib/Settings/profiles/`.

Used by [[decidiq-example-sets]].
