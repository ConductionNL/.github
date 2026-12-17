---
name: nc-app-group-restriction-publicpage
description: How Nextcloud app-group restriction interacts with @PublicPage vs @NoAdminRequired routes (verified live)
metadata:
  node_type: memory
  type: reference
  originSessionId: e268cc35-292f-4328-8b89-1f1f2efa3955
  hub: hub_patterns-openregister-and-ui
  visibility: public
---

Nextcloud's *"Limit app to groups"* setting (`occ app:enable <app> --groups <group>`) gates route dispatch by `IAppManager::isEnabledForUser()`. **Verified live on OpenRegister 2026-05-26:**

- **`@NoAdminRequired` / admin / any non-public route → BLOCKED (HTTP 412)** for any user *outside* the group — including admins who aren't in the group, and other apps calling on a non-group user's behalf.
- **`#[PublicPage]` routes → BYPASS the restriction entirely** — reachable by anyone in/out of the group, AND by fully anonymous callers (no login).

Implication for **data-platform apps** (OpenRegister): NC app-group restriction is all-or-nothing per user and is the *wrong* granularity if the app's read/data APIs are consumed by other apps for all users. To keep read/object APIs reachable while group-restricting the *management* UI: mark the **read** endpoints `#[PublicPage]` (objects + schema reads in OR already are; register reads were the outlier) and keep **write/management** endpoints non-public (so the restriction naturally limits management to the group). Because `@PublicPage` also allows anonymous access, add an in-controller "logged-in unless the resource is published" guard (reuse `published`/`depublished` entity fields) so definitions don't leak to the open internet. Object endpoints stay safe because `ObjectService`/`PermissionHandler` still enforce `_rbac`/`_multitenancy` against the resolved session user even on a `@PublicPage` route.

Test recipe: create a group the test user is NOT in (OCS API — `occ user:add` fatals on a Sabre/CalDAV xmlSerialize incompat in this env), `occ app:enable openregister --groups <g>`, hit endpoints as the out-of-group user, then ALWAYS restore with `occ app:enable openregister` (un-restrict) — other things depend on OR. See [[or-objectservice-api]], [[fleet-hydra-gates-sweep]].
