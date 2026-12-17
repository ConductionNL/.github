---
name: lazy-di-cannot-make-extends-lazy
description: "A controller EXTENDING a class from another app 500s EVERY route when that app is absent — NC's router reflects every controller, and no amount of lazy DI makes inheritance lazy"
metadata:
  node_type: memory
  type: reference
  originSessionId: c4ba9dbc-9433-4db6-8844-a3bd295e72c7
  modified: 2026-08-04T07:40:04.467Z
  hub: hub_patterns-openregister-and-ui
  visibility: public
---

launchpad's `HealthController`/`MetricsController` extended
`OCA\OpenRegister\AppHost\Controller\Generic*Controller`, and launchpad declares
**no dependency** on openregister. On an instance without OR, **every route in
launchpad returned 500** — not just `/api/health` and `/api/metrics`.

🔑🔥 **The mechanism: `OC\Route\Router::getAttributeRoutes()` calls
`new ReflectionClass()` on every controller while scanning attribute routes.**
Reflecting loads the class → loads its parent → missing parent is a fatal. It
happens during route MATCHING, before any request reaches any controller.

🔑🔥 **A LAZY DI REGISTRATION CANNOT MAKE A CLASS-LEVEL `extends` LAZY.** The app
had already tried: `registerObservability()` named the OR classes only as
**strings** inside lazy factory closures, with a comment asserting "a
disabled/absent OpenRegister never fatals NC bootstrap". False — inheritance is
resolved by the autoloader, not the container, so the closure never ran. *A
careful mitigation plus one `extends` is still an outage.*

**Fix (lp#24):** extend `OCP\AppFramework\Controller`; hold the foreign
collaborators as **nullable `object`**, resolved via a helper that `try`s
`$container->get('Fully\\Qualified\\Name')` and returns null. A foreign **class
constant** is a real compile-time ref — `PrometheusRenderer::CONTENT_TYPE` had
to be inlined.

## ⚠️ CORRECTED 2026-08-04 — only the class HEADER is fatal; a typed param is NOT

I had recorded "untyped matters — a parameter TYPE is also a compile-time class
reference." **That is wrong for the declaration/reflection path**, and it nearly
made me "fix" openconnector's already-correct `HealthController`. Measured, with
an autoloader that refuses to define `OCA\OpenRegister\*`:

| shape | autoload attempts | result |
|---|---|---|
| `__construct(?Absent\X $d = null)` + `ReflectionClass`, `getMethods()`, `getType()->getName()` | **0** | declares & reflects fine |
| `class C extends Absent\Parent` | 1 | **fatal `Error`** |

🔑 **`extends`/`implements` resolve at class-DECLARATION time via the autoloader
— unavoidable. A parameter type is only a *string* until something resolves it.**
`ReflectionNamedType::getName()` returns that string without autoloading.

🔑🔥 So a nullable typed param is hazardous in exactly ONE case: **the container
AUTOWIRES it** (reads the type name, calls `$container->get($name)` → autoload).
An explicit `registerService(X::class, fn() => new X(..., delegate: null))`
factory never autowires, so `?ForeignClass $delegate = null` is safe there — and
it reads far better than untyped `object`. Untyped `object` remains the
belt-and-braces choice when the service IS autowired.

🔑 Corollary for scanning: the detector only needs the class **header**
(`extends`/`implements` naming an imported foreign type). `use` statements alone
are inert — and `Foo::class` does **not** autoload either. Scanned all 21 fleet
repos this way (controls run against a known-bad and known-good tree in both
directions; an earlier detector version returned a **false zero on the known-bad
tree** — a `\\\\` inside a quoted heredoc, so verify the control BEFORE trusting
a clean sweep). Fixed: launchpad lp#24, nldesign #208, pipelinq #683,
docudesk #369, procest #720, openconnector #1137.

🔑 Pinned by `tests/Unit/Controller/NoCompileTimeOpenRegisterDependencyTest.php`
— no controller may extend/implement/import a foreign-app type, checked in the
aliased form too (`use …\Foo;` + `extends Foo`), with a control asserting the
scanner really sees 20+ controller classes.

⚠️ Nothing in 1513 unit tests caught this: **the suite never loads the router.**
It surfaced only from enabling a dead CI gate — see
[[named-arg-on-a-variadic-breaks-qb-select]] for the same session's
other green-but-dead finds, and note launchpad's Newman collection still asserts
OR-backed behaviour while the shared workflow installs no sibling apps.

Related: [[a-403-body-parsed-as-empty-success]],
[[ocp-stubs-autoloaded-brick-the-instance]].
