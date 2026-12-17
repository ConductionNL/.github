---
name: shared-service-context-leaks-between-callers
description: "OpenRegister's ObjectService keeps register/schema as instance state — a pending schema ref left by one caller is re-resolved inside a LATER caller's register, and the error names a schema that call never mentioned."
metadata:
  node_type: memory
  type: reference
  originSessionId: 400eff6d-53e0-4564-a884-e6c802dfeba6
  modified: 2026-08-28T09:05:00.000Z
  hub: hub_blast-radius
  visibility: public
---

**Symptom that makes no sense until you know the cause:** every read of an `openconnector` object failed with

```
Schema slug "application" is not carried by register "openconnector" (id 65)
```

while the caller had asked for `synchronization`. **The schema named in the error belonged to a previous caller.** It broke `occ` commands and the HTTP object API alike, and it blocked a migration-coverage sweep completely — nothing could be read, so nothing could be judged.

**Cause.** `ObjectService::setSchema()` remembers its RAW ref (`currentSchemaRef`) so a later `setRegister()` can re-resolve it inside the register the caller names — that is deliberate, and it is what makes the two setters order-independent. But it is instance state on a **shared** service, and `find()` calls `setRegister()` *before* setting its own schema. Any ref left behind by an unrelated earlier caller gets re-resolved inside the new call's register. Plenty of callers leave one: `TagsController`, `BulkController`, `BookmarkLinksController`, `EmailsController`, the other link controllers, `ArchivalRetentionTask` — all call `setSchema()` directly and never clear it.

**Fix (openregister#2790):** clear `currentSchemaRef` on ENTERING `find()`. The `finally` already cleared it on the way out (BUG-OBJ-13 / openregister#1520), whose own comment explained exactly why a stale ref is dangerous — the guard had simply been applied at one end only. The register boundary itself is untouched; only *whose* ref it applies to changes.

**The generalisable lesson:** when a service carries request context as instance state, isolation must be symmetric — entering AND leaving. A one-sided guard reads as complete and fails on the other side. Look for `$previousX = $this->currentX` snapshots and check whether every piece of context is in them.

**Diagnosing this class of bug:** the error naming something the caller never mentioned is the tell. Reproduce in a unit test by setting the poisoned state first, then making the innocent call — mine matched the instance stack frame-for-frame (`RegisterScopedSchemaResolver:188` ← `ObjectService:505` ← `:738`), which is what proved the hypothesis rather than merely fitting it.


## 2026-08-27: four fixes in, and `setRegister()` was still open

Every guard so far protects an **operation** — `find()` (#2790), the save path (#2803), the read path (#2918), plus single-use (#2792). **`setRegister()` is not an operation and had no guard**, so it took whatever ref was pending, re-resolved it inside the register the caller had just named, and threw.

Measured with #2918 already merged and running: **every public read of a portaliq portal** failed with

```
Schema slug "application" is not carried by register "portaliq" (id 35)
```

`PortalResolver` calls `setRegister('portaliq')` first and `setSchema('portal')` after — the CORRECT order — and never mentions `application`. The slug is buildiq's, left pending because buildiq registers navigation from `Application::boot()` on every request. The portal served its shell and answered `not_found` for its own site, menus, pages and glossary: a whole app's public surface down over a slug it does not own. **Third app hit by this shape** after openconnector and pipelinq.

**Fix (openregister PR #2963):** `setRegister()` discards a pending ref it cannot resolve instead of throwing, and clears `currentSchema` with it — so a caller that really did chain `setSchema('typo')->setRegister($r)` fails at its operation with a missing schema context rather than silently reading the wrong table.

**🔑 Client-side immunity, for a leaf app that cannot wait for the platform fix.** Neither slug order is safe: `setRegister()` first hits a foreign pending ref, and `setSchema('slug')` first resolves inside whatever register was left in the context. Pass the **resolved Schema ENTITY**, schema first, register second — the entity branch clears the pending ref and resolves nothing:

```php
$schema = $schemaMapper->findByApplicationAndSlug(slug: 'page', application: 'portaliq');
$objectService->setSchema(schema: $schema);      // entity: clears the ref, no resolution
$objectService->setRegister(register: 'portaliq');
```

`findByApplicationAndSlug` (not `find`) is also what stops a generic slug — `page`, `menu`, `portal` — resolving to another app's schema on a ~20-app instance. Portaliq does this in `lib/Service/PortalRegisterContext.php`.

Related: [[or-gotchas]], [[a-cross-app-id-reference-is-a-runtime-lookup]].
