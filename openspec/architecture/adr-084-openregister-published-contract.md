# ADR-084: OpenRegister Publishes Its Consumed Surface as an Interface

> **Keeps ADR-084; a second document shared this number until 2026-08-26.**
> [The Public Portal Runs the Shared Manifest Runtime](adr-109-public-portal-shared-runtime.md) also claimed `ADR-084` and is now **ADR-109**. This document keeps
> the number because the fleet's citations of "ADR-084" overwhelmingly mean it.
> A pre-2026-08-26 citation reading "ADR-084" may still intend ADR-109 — check the
> surrounding sentence.

## Status
Proposed

## Date
2026-08-14 (unblocks the ADR-083 rollout; see ADR-022, ADR-083)

## Context

ADR-083 rule 1 says a class that needs OpenRegister's `ObjectService` declares
it as a constructor-promoted, typed property. Seven rollout PRs applied that to
`lib/` and every one of them stopped at the same wall.

### A leaf app cannot mock what it cannot load

Removing `ContainerInterface` and typing the parameter is the point of the ADR.
But the moment the type is real, the test double has to satisfy it:

```
TypeError: PolicyMatchService::__construct(): Argument #4 ($objectService)
must be of type OCA\OpenRegister\Service\ObjectService, class@anonymous given
```

The double cannot *be* an `ObjectService` because the class will not load.
OpenRegister is a separate Nextcloud app; it is absent from a leaf app's
standalone composer test environment. Every app's `tests/bootstrap.php` already
declares stubs for OpenRegister *events and interfaces* for exactly this reason.

No amount of test editing fixes that. It is a missing prerequisite, not a
migration chore.

### The alternative is not eight hand-rolled doubles. It is already ten.

The first count said "exactly one app ships a stub", because it looked for one
*path* — openconnector's `tests/stubs/OCA/OpenRegister/Service/ObjectService.php`.
Searching for the *declaration* finds **ten, in six different layouts**:

| app | methods declared |
|---|---:|
| opencatalogi | 13 |
| docudesk | 12 |
| openbuild | 12 |
| openconnector | 10 |
| hermiq | 8 |
| pipelinq | 7 |
| softwarecatalog, zaakafhandelapp, scholiq, decidesk | 0 |

Against a real class of **88 methods**. Their **union is 23** — ten files, ten
maintainers, and between them barely a quarter of the surface.

The four declaring **zero** methods are the sharpest case: an empty shell
satisfies a type-hint and checks nothing, so every call through it is unverified
by construction.

So the drift this ADR prevents is not a future risk from vendoring seven more
copies. **It is the current state, ten times over**, and on this fleet a stale
double has already reported a security hole that did not exist.

### The untyped hop was hiding real defects

Not a hypothetical benefit. Resolving call receivers properly turned up
`openbuild`'s `VersionPromotionService` calling `$this->objectService->getLockInfo()`
— a method `ObjectService` does not have; it lives on `LockHandler`. PHPStan
found it and the finding was suppressed with `@phpstan-ignore-next-line
method.notFound`. The call sits inside `catch (Throwable)`, so **it has been
silently returning null instead of taking a lock**, indefinitely.

That is what an unloadable dependency costs even when nothing crashes: the tools
that would catch a typo cannot run, so a suppression looks like a fix.

## Decision

**OpenRegister publishes the surface it is consumed through, as interfaces it
owns. Consumers type-hint the interface, never the concrete class.**

1. **`OCA\OpenRegister\Contract\ObjectServiceInterface`** — the data-access
   surface. **`OCA\OpenRegister\Contract\ObjectEntityInterface`** — the object
   as a consumer sees it. `ObjectService` and `ObjectEntity` implement them.

2. **Scope is measured per CLASS, not per call.** This is the part that is easy
   to get wrong, and the first draft did:

   | scope | consumer classes fully covered |
   |---|---|
   | the 8 most-called methods | 587 / 1001 (58%) |
   | the 25 published | 819 / 829 (98.8%) |

   A class can only type-hint the interface if **every** method it calls is on
   it. Ranked per call, eight methods look sufficient; per class they strand
   414 apps' classes on the container hop the ADR exists to remove — and those
   414 are invisible in the per-call ranking.

   The denominator was wrong too. **Two apps ship their own class named
   `ObjectService`** (openconnector, zaakafhandelapp), which the first count
   silently folded in. Resolving the receiver gives 829 classes calling 28
   distinct methods.

3. **Omissions are named, never silent.** 25 of 28 are published. The four left
   out, and the ten classes they hold back, are listed in the interface's own
   docblock: `renderEntity()` (a contravariance conflict), `getMapper()`
   (returns an OpenRegister type), `getOpenRegisters()` (belongs to a leaf app's
   own class), `getLockInfo()` (does not exist).

4. **Parameters narrow, returns widen.** Contract parameters are identifiers
   (`string|int`), never OpenRegister entities. PHP's parameter
   **contra**variance lets the implementation keep accepting `Register|Schema`
   objects, so nothing inside OpenRegister changes. Returns are the entity
   *interface*, satisfied **co**variantly by `ObjectEntity`.

   A contract that named a class the consumer cannot load would reproduce the
   problem one level down.

5. **A magic method does not satisfy an interface.** `ObjectEntity`'s contract
   getters were `@method` annotations over Nextcloud's `Entity::__call`. PHP
   checks *declared* methods, so `implements` would have been a fatal error with
   the annotations alone. They are now explicit, and their `@method` shadows are
   removed so annotation and declaration cannot drift.

6. **Binding is the composition root's job.** An app binds the interface to the
   concrete service in `lib/AppInfo/Application.php`. Nextcloud autowires
   concrete classes across apps but not interfaces, so the binding is explicit
   by necessity — which also makes it the one place the dependency is stated.

## Consequences

- **The ADR-083 rollout is unblocked.** A leaf app's test double implements the
  interface, which *is* loadable, so the constructor type-hint stops being an
  unmockable wall.
- **One definition instead of eight.** The contract is owned by the app that
  implements it, and it cannot drift from the implementation without PHP
  refusing to declare the class.
- **Static analysis works across the boundary again.** openbuild's dead
  `getLockInfo()` call is the first thing it catches; there is no reason to
  think it is the last.
- **Widening the contract is a deliberate act** and should follow a measurement.
  Narrowing it is a BC break for every consuming app.

## Distribution

The interface has to reach two audiences, and one package cannot serve both.

| where | audience | why it must be there |
|---|---|---|
| `openregister/lib/Contract/` | openregister, at **runtime** | `implements` is resolved at autoload. A require-dev package is absent from a production install (`composer install --no-dev`), so an interface that lived only there would make **every OpenRegister route fatal** — the exact failure ADR-083 rule 2 exists to prevent. |
| `.github/hydra-gates/contracts/` | leaf apps, under **PHPUnit** | A leaf app cannot load a class from another Nextcloud app. `conduction/hydra-gates` is *already* require-dev in every app, so shipping the interface there lands it in each consumer's `vendor/` **with no composer change in any app**. |

A standalone package was considered and rejected as unnecessary machinery:
`conduction/hydra-gates` is published from a repo-root `composer.json` in
`ConductionNL/.github`, and OpenRegister's root is already the app package, so a
separate contract package would need its own repo plus Packagist registration to
solve a problem the existing dev dependency already solves.

**Two copies is a drift risk, and an intention to keep them in step is not a
mechanism.** So the copies MUST be byte-identical, and **gate-67
`openregister-contract-parity`** enforces it: it compares `lib/Contract/` against
the shipped copy in `vendor/conduction/hydra-gates/`, and fails on content drift,
on a file shipped but not implemented, and on a file canonical but not shipped.
The check is symmetric on purpose — a checker walking only one side passes every
one-sided drift.

That is what makes "one definition" a property of the build rather than of
anyone's discipline.

## Verification

`php -l` does not check inheritance, so it says nothing about whether an
implementation satisfies an interface. Compatibility is proven by a probe that
**declares both classes on PHP 8.4** under the real autoloader:

```
OK  ObjectService implements ObjectServiceInterface
OK  ObjectEntity  implements ObjectEntityInterface
VARIANCE OK — PHP accepted every signature
```

**The probe was shown to fail before it was trusted.** Widening
`getUuid(): ?string` to `getUuid(): string` in the interface produced
`Declaration ... must be compatible with ...`; reverting restored the pass. A
compatibility check that has never refused anything is not evidence.

It earned its keep immediately: the first draft declared
`saveObject(array|ObjectEntityInterface $object)`, which is **narrower** on the
implementation side (`array|ObjectEntity`) and would have made OpenRegister's
own class illegal at autoload.

## Related

- **ADR-022** — apps consume OpenRegister abstractions, including RBAC.
- **ADR-083** — OpenRegister is a constructor-injected, runtime-guarded
  dependency. Rule 1's type-hint is *this* interface.
- **openregister#2498** — the interfaces and the `implements` declarations.
- **.github#463** — gate-67 `openregister-contract-parity`, plus the copy
  shipped to consumers in `hydra-gates/contracts/`.
- **openbuild#204** — the dead `getLockInfo()` lock check this measurement
  turned up.
