---
name: a-shared-route-table-declares-routes-the-app-cannot-serve
description: "Routes::standard() declared /api/store/items for every AppHost app, but only Bootstrap::register() bound the controller, so three apps returned 500."
metadata:
  node_type: memory
  type: reference
  originSessionId: c63f71ff-7620-4d21-9497-b3d33f5e4d6d
  modified: 2026-09-04T04:37:43.931Z
  hub: hub_release-and-branch-protection
  visibility: public
---

Found 2026-09-03/04. OpenRegister's store plane (or#3365) added
`/api/store/items` to `AppHost\Routes::standard()`. The controller binding lives
in `Bootstrap::register()`. **Not every adopter calls that.** An app can take
the canonical route table and bind its controllers by hand, and then it serves a
route it cannot resolve.

Nextcloud answers an unresolvable controller with **HTTP 500 at dispatch, not
404**, because the route matched and the class did not exist:
`QueryNotFoundException: Could not resolve OCA\Decidiq\Controller\StoreController`.

**Measured on the running instance, not inferred:**

| app | `/api/store/items` | why |
| --- | --- | --- |
| decidiq, filinq, planninq | **500** | `Routes::standard()`, hand-rolled bindings, no `register()` |
| keepiq | 412 | calls `register()` |
| dossiq | 412 | ships its own `StoreController` |

🔑 **The route table and the DI bindings are two halves that ship in different
files, and nothing checks they agree.** The comment above the declaration
already warned that declaring was only half the wiring. It assumed the other
half always happened. A grep for who calls `Bootstrap::register()` versus who
adopts `Routes::standard()` is the whole audit, and it takes one command.

🔑 **A 412 is not proof the store works.** It is `{"message":"CSRF check
failed"}` — the controller resolved and middleware rejected the call. To see the
real answer, call it from the app's own page with `OC.requestToken`; a correct
empty store answers **200 `{"outcome":"not_configured","cards":[],"kinds":[]}`**.

🔑 **CLI proves the binding, HTTP proves the deploy.** `opcache.enable_cli` is
Off, so `php -r` resolving the controller says nothing about the web process,
which was still serving a cached `RegistrationBootstrap.php`. Both were needed.

**The fix shape, which the analysers dictate.** A class-string plus
`method_exists()` is rejected by phpstan as *always false* — it is right, the
guard could never fire. The fleet's working shape (keepiq, larpingapp, buildiq,
planninq) is: `OpenRegisterAutoloader::register()` for the prelude, a real
`use OCA\OpenRegister\AppHost\Bootstrap`, `class_exists(Bootstrap::class)` in
the SAME method (psalm does not carry the narrowing across a call), the call in
`catch (\Throwable)`, and `@SuppressWarnings(PHPMD.StaticAccess)` with a reason.
Copy that, do not invent one. `OC_App` also needs a psalm `UndefinedClass`
suppression: it is server-private and absent from `nextcloud/ocp`.

Fixed by or#3394 (`Bootstrap::aliasStoreController()`), decidiq#1134,
filinq#1003, planninq#556. See
[[an-apphost-route-needs-two-steps-declaring-it-and-binding-it]] and
[[store-over-federated-config]].
