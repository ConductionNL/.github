---
name: or-searchobjectsbyslug-returns-objects
description: "OR's searchObjectsBySlug() returns ObjectEntity OBJECTS keyed by `id`, not arrays keyed by `uuid` — an `is_array($app)` guard is never true and silently fails open/closed"
metadata:
  node_type: memory
  type: reference
  originSessionId: 11c30c71-bfd9-41df-8d1e-f43b9c09126e
  hub: or-gotchas
  visibility: public
---

`OCA\OpenRegister\Service\ObjectService::searchObjectsBySlug()` returns **ObjectEntity
objects**, not arrays. Serialised (`jsonSerialize()`) the id is `id` (and `@self.id`) —
there is **no `uuid` key**.

Consumers that wrote `if (is_array($app)) { $permissions = $app['permissions']; } else { $permissions = []; }`
therefore **never once read the object**. Found in openbuild `ExportsController` 2026-07-12
(fixed in openbuild#156):

- `isAuthorisedForApplication()` silently produced an **empty permissions set → every
  non-admin was denied**. Only the NC-admin bypass above it kept the endpoint working, so
  nobody noticed.
- The unit-test stub returned a plain **array keyed by `uuid`**, which is exactly why the
  broken guard looked correct in tests. A green test suite proved nothing.

**How to apply:** normalise with a `toArray()` helper (`is_array` → as-is; `is_object` +
`method_exists(…, 'jsonSerialize')` → serialise; else `[]`). Read the id as
`$app['id'] ?? $app['@self']['id'] ?? ''`. Before trusting any stub of an OR service,
verify the real return shape against the running instance:
`docker exec -u www-data nextcloud php -r 'require "/var/www/html/lib/base.php"; …'`.

Related: [[or-objectservice-api]], [[no-mock-fixes-real-functionality]]
