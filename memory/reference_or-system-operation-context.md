---
name: or-system-operation-context
description: "OpenRegister SystemOperationContext — scoped RBAC elevation for user-less app writes (config import, repair steps, webcron listeners)"
metadata:
  node_type: memory
  type: reference
  originSessionId: a1ecb193-0805-4664-92de-b64c1078e13f
  hub: or-gotchas
  visibility: public
---

OpenRegister RBAC **fails closed for anonymous principals** (#1955): create/update/delete are denied unless the schema grants the `public` group. Correct for requests — but **Nextcloud boots apps BEFORE the session user is resolved, and webcron requests never have a user**, so every app-initiated write (importing the app's own shipped register config, repair-step seeds/migrations, event listeners reacting to webcron-created objects) was denied as `User 'Anonymous' does not have permission to ...` on **every boot**. This was the single biggest dev-log noise source (thousands of warns/2h across openbuild/docudesk/pipelinq/shillinq/procest/softwarecatalog).

The only prior trust was `PHP_SAPI === 'cli'` in `MultiTenancyTrait::hasRbacPermission()` — so the SAME operation succeeds under `occ`/CLI cron and fails under webcron/boot.

**Fix (merged or#365):** `OCA\OpenRegister\Service\SystemOperationContext::run(callable)` + `isActive()` — depth-counted, code-only scope, released in `finally`. Honoured in `MultiTenancyTrait::hasRbacPermission()` and `PermissionHandler::hasPermission()` exactly where CLI is already trusted. `ConfigurationService::importFromApp()` self-wraps (an app importing its own shipped config is code-initiated by definition). Public entry for consuming apps: **`ObjectService::runAsSystem(callable)`**.

**App adoption pattern** (back-compat with released OR that lacks the method):
```php
if (method_exists($objectService, 'runAsSystem') === true) {
    $objectService->runAsSystem(fn () => /* OR read/write */);
} else {
    /* direct call as before */
}
```
NEVER wrap handling of user-supplied request data — only code/shipped-data operations. Controllers taking user input keep default RBAC.

Related: [[or-mdm-trust-and-repair-step-writes]] (repair steps can't update `__system__`-owned objects — a DIFFERENT constraint: elevation gets you write permission, but key idempotency on the TARGET is still required). [[or-searchobjectsbyslug-returns-objects]].

Addendum (c16bbb9a, openregister #4116, 2026-09-28): `SystemOperationContext::run()` lifts RBAC but NOT the organisation check; `verifyOrganisationAccess()` has no system bypass and a portal request acts in the default organisation, so wrapping `RegisterMapper::update()` still refuses writes to another organisation's register, and it fires register-updated activity, webhooks and notifications. Pattern that works: a narrow writer (`RegisterFolderRecorder`) that writes one column only while empty or unchanged and fires no update event.

Addendum (harvest 2026-10-26, session a2e60d1a, pipelinq #2385, 2026-10-10): `saveObject(silent: true)` does NOT suppress `ObjectCreatedEvent` / `ObjectUpdatedEvent`, although `ObjectServiceInterface`'s docblock says so; it only skips the audit-trail row and the inverse-relation pass. The real silence switch is the system scope: writes made inside `SystemOperationContext::run()` (entered by `ObjectService::runAsSystem()`) have their lifecycle events held back by the private `MagicMapper::suppressLifecycleEvents()`, which also silences notification rules and activity entries that hang off those events. pipelinq's task-name backfill repair step checks that `SystemOperationContext` and the gate exist and are active before each write, and writes nothing (logging why) on an older OpenRegister.

Addendum 16 Oct 2026 (dossiq #4008, #4009): `runAsSystem` drops RBAC and tenant scoping only when NO Nextcloud user is signed in (`MagicRbacHandler::isTrustedSystemCaller`). Inside a signed-in request (a mandate holder, a handler) the read stays scoped and silently finds nothing: dossiq's case steps came back `[]` for Linda, and a resident's dossier in opencatalogi looked "gone". It also covers object rights only, not file reads: case files live in the openregister account's home, so a handler's file lookup returned nothing and the Woo publication shipped with no documents while answering 200. Use `UnscopedObjectReader` for scoped reads and `FileService::getFileById()` for files; refuse with an error rather than publishing half.

- 5 Oct 2026 (shillinq #1884): `DunningTickJob`'s OR reads returned rows under CLI cron but nothing under AJAX/webcron, so no reminder would ever be sent. The fix wraps the pass in `runAsSystem()`.
- Unverified lane claim: in SaaS mode the system context is refused even on CLI.
