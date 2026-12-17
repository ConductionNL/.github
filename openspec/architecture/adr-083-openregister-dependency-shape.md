# ADR-083: OpenRegister Is a Constructor-Injected, Runtime-Guarded Dependency

## Status
Proposed

## Date
2026-08-14 (gate-7 rewrite; see ADR-022)

## Context

ADR-022 requires apps to consume OpenRegister's abstractions **including RBAC
on data**. Every app does. Almost none of them says so in a way a reader — or
a tool — can see.

The dominant shape is a lazy container lookup inside a private accessor:

```php
private function getObjectService(): object {
    return $this->container->get('OCA\OpenRegister\Service\ObjectService');
}
```

The dependency is announced nowhere. It is not in the constructor, not in the
`use` block, not in any type. It appears mid-method, as a **string**.

### What that cost, measured

Gate-7 (`no-admin-idor`) reported **50 findings on pipelinq**. Every one was a
correctly-delegated endpoint: `ObjectService::findAll` is declared

```php
public function findAll(array $config = [], bool $_rbac = true, bool $_multitenancy = true): array
```

so a plain `findAll(config: [...])` already runs under RBAC, and `_rbac: false`
appears nowhere in pipelinq outside `lib/Repair/*` migration jobs. The gate was
not detecting missing authorisation. It could not **see** the delegation,
because the only evidence was a string literal.

The same opacity misled a human review of the same code on the same day: the
controller was read, `LoyaltyReportingService` was seen, and "the app has its
own services, so it must guard itself" was concluded and written down. It was
wrong. A reader with grep and an hour got the authorisation story backwards.
That is the actual cost of the pattern, and it is not hypothetical.

### The shape is split across the fleet, not universal

Measured 2026-08-14 over `lib/`, on the 18-app scope of record:

| app | container lookup | constructor-injected | own mapper |
|---|---:|---:|---:|
| shillinq | 244 | 0 | 4 |
| pipelinq | 114 | 0 | 3 |
| decidesk | 81 | 8 | 0 |
| softwarecatalog | 29 | 3 | 0 |
| opencatalogi | 28 | 1 | 0 |
| procest | 22 | 0 | 11 |
| docudesk | 16 | 0 | 4 |
| openbuild | 10 | 38 | 22 |
| openconnector | 3 | 6 | 8 |
| larpingapp | 3 | 0 | 0 |
| launchpad | 2 | 0 | 68 |
| portaliq | 1 | 0 | 2 |
| scholiq | 1 | **114** | 3 |
| hermiq | 1 | **56** | 28 |
| zaakafhandelapp | 1 | 12 | 4 |
| nldesign | 0 | 0 | 0 |
| doriath | 1 | 0 | 89 |
| openregister | — | — | — |

**scholiq and hermiq already inject at scale and install fine.** This ADR is
not proposing an untried shape; it is picking the one two apps already prove
works, and retiring the other.

Out of scope: **doriath** owns its own storage by design (89 mapper files, one
lookup); **nldesign** has no data layer; **openregister** is OpenRegister.

### Why the lookup exists, and why that reason has expired

The lookup is defensive: a leaf app cannot hard-depend on a class from an app
that may not be installed. But the dependency is not optional. pipelinq's own
`appinfo/info.xml` calls it **HARD** and raises the Nextcloud floor to 32
because of it. The app does not work without OpenRegister. The laziness buys
nothing and costs the whole authorisation story.

### The constraint that is real

From the same `info.xml`, and it is correct:

> *"Because the reference is in the CLASS HEADER it is fatal at autoload, not
> lazily degradable."*

`extends` or `implements` against an OpenRegister class is fatal the moment the
class is autoloaded — every route 500s, including the one that would have told
the admin what is wrong. **Constructor injection is not that.** It is resolved
when the service is constructed, so a route that never constructs it never
fails.

That difference is the whole reason this ADR can ask for injection and still
promise a working start screen.

### App-to-app dependency is not declarable

There is no mechanism in `app-info.xsd` to require another app; pipelinq's
`info.xml` says so in a comment. Detection is therefore a runtime
responsibility, which is why this ADR has to specify it rather than defer to
packaging.

## Decision

1. **Inject an UNCONDITIONAL dependency; do not look it up.** A class that
   needs OpenRegister's `ObjectService` on its normal path declares it as a
   constructor-promoted, typed property.

   **Type-hint the published interface, not the concrete class** —
   `OCA\OpenRegister\Contract\ObjectServiceInterface` (**ADR-084**), bound to
   the implementation in `lib/AppInfo/Application.php`.

   This is not a style preference; the rollout does not work without it. Typing
   the concrete class makes the dependency unmockable, because a leaf app's
   standalone test environment cannot load a class from another Nextcloud app:

   ```
   TypeError: __construct(): Argument #4 ($objectService) must be of type
   OCA\OpenRegister\Service\ObjectService, class@anonymous given
   ```

   Seven rollout PRs completed `lib/` and stopped here. ADR-084 exists to
   remove this wall, and rule 1 is unenforceable until it lands.

   **Exception — the optional-capability path.** Where a class reaches for
   OpenRegister *only after establishing that it is installed*, the lookup
   stays. Deferring construction is the whole point of that shape, and
   injecting the dependency would defeat it:

   ```php
   if ($this->isOpenRegisterAvailable() === false) {          // isInstalled('openregister')
       return ['success' => false, 'message' => 'OpenRegister is not installed or enabled.'];
   }
   $configurationService = $this->container->get('OCA\OpenRegister\Service\ConfigurationService');
   ```

   Injecting *that* dependency would make the whole service unconstructable on
   an instance without OpenRegister and turn the clean message into a 500 —
   the exact failure rule 3 exists to prevent. **portaliq had already written
   it correctly, and the first cut of this ADR would have had us break it.**

   **A guard can be written three ways, and all three count.** The exception is
   about whether the reach is *conditional*, not about which idiom expresses it:

   | form | example | share |
   |---|---|---:|
   | ask the app manager | `isInstalled('openregister')`, `in_array(…, getInstalledApps())` | 112 |
   | ask the autoloader | `class_exists('OCA\OpenRegister\…')` | 8 |
   | try, and degrade | `catch { log; return []; }` | 442 |

   A `catch` that **rethrows** is not a guard. It is an unconditional
   dependency dressed as a conditional one, and rule 1 applies to it in full.

   **The count moved four times, and every move was the rule being too broad
   rather than the fleet changing.** 1263 → 1010 → 883 → **441**. The
   difference — 822 call sites — is code that was already correct and that an
   unqualified rule 1 would have had us rewrite into 500s.

   The lesson generalises past this ADR: a rule derived from one observed
   idiom will mistake every other correct idiom for debt, and the gate that
   enforces it will do so at fleet scale and with a straight face. Survey
   first, then write the rule.

2. **Never inherit from an OpenRegister class.** No `extends` / `implements`
   against `OCA\OpenRegister\…` in a class header. It is fatal at autoload and
   takes the diagnostic surface down with it. Compose instead.

3. **The default route stays core-only.** The page controller behind an app's
   start screen depends on core (`IAppManager`, `IInitialState`) and must not
   transitively construct an OpenRegister-dependent service. It provides
   availability to the frontend, which renders an install prompt rather than an
   error:

   ```php
   $this->initialState->provideInitialState(
       'openregister_available',
       $this->appManager->isInstalled('openregister')
   );
   ```

   hermiq already does exactly this for opencatalogi; this generalises it.

   **No app satisfies this rule today, including the one that models the
   signal.** Measured 2026-08-14: hermiq's `DashboardController` — the very
   controller that publishes `opencatalogi_available` — constructor-injects
   `OCA\OpenRegister\Db\OrganisationMapper`. Without OpenRegister the
   controller cannot be constructed, so the start screen 500s instead of
   rendering the prompt that would tell the admin why. pipelinq's and
   openbuild's dashboard controllers declare no service dependencies at all
   and are the closest to conforming, though neither has been traced
   transitively.

   That is the evidence for enforcing rule 3 mechanically rather than by
   convention: the app most likely to have got it right did not.

4. **Check the version floor, do not install.** An app MAY compare
   `IAppManager::getAppVersion('openregister')` against its floor and report
   the result on the start screen. An app MUST NOT install or update
   OpenRegister for the admin. The only thing that can fetch from the app store
   is `OC\Installer` (`installApp` / `updateAppstoreApp` / `downloadApp`) —
   namespace `OC`, **private API**, no BC guarantee. It also bypasses admin
   consent and needs network plus an enabled app store, from inside a repair
   step where failure is hardest to report. Detect, inform, and link the admin
   to the store page.

## Consequences

- The dependency becomes visible at the top of every class that has it, and
  legible to review and to tooling. Gate-7's Pattern 2b clears it one hop out
  without special-casing a string literal.
- Failure moves from a `RuntimeException` deep inside a call to an explicit
  construction failure on a route that was already going to need the service.
- The start screen is reachable on an instance without OpenRegister, and says
  so. That is a behaviour to test, not to assume — an app whose start screen
  transitively touches a data service will 500 instead, which is rule 3's
  entire point.
- **441 call sites** change, not the 1263 the first sweep counted. The other
  822 are the rule-1 exception in one of its three forms, or openregister's
  own, and stay exactly as they are. Mechanical per site, but it is not a single PR, and it follows the
  gate rather than preceding it.

  The count moved twice for reasons worth naming, because both are instrument
  errors rather than the fleet changing under us. It was first reported as
  ~556 **files** and later as 1263 **call sites** — a unit change, not a
  regression. And the first fleet measurement was taken against local
  checkouts, three of which had no `.git` at all and were silently resolving
  to a different repository; the numbers here are measured against
  `origin/development`.

## Enforcement

**gate-66 `openregister-dependency-shape`** (`.github#453`), three checks, each
able to fail:

- an **unguarded** `container->get('OCA\OpenRegister\…')` under `lib/` — a
  lookup behind an availability check is the rule-1 exception and is not
  reported (`.github#458`);
- an `OCA\OpenRegister\…` reference in a class header (`extends` / `implements`);
- a default route that transitively constructs an OpenRegister-dependent
  service.

The third protects the promise in rule 3 and was written to fail on a real app,
not only on a fixture: it reports hermiq's `DashboardController` today.

The gate does not apply to OpenRegister itself (`.github#454`). Inside it every
file declares `namespace OCA\OpenRegister`, so "references OpenRegister" is
true of the whole tree and carries no information — the same boundary gate-7
draws between its Pattern 2 and Pattern 2b.

### What the gate got wrong first, and why it is recorded here

Both corrections landed within hours of the gate, and both were the gate
misreading correct code:

- it reported **openregister's own controller twice** for naming its own
  namespace;
- it reported **106 correct optional-capability lookups** as violations. Had
  the fleet-wide rollout run before that was caught, every one would have
  become a 500 on an instance without OpenRegister.

A gate derived from an ADR inherits the ADR's blind spots. Rule 1 as first
written said "no `container->get`" without qualification, and the gate
faithfully enforced a rule that was too broad.

## Related

- **ADR-022** — apps consume OpenRegister abstractions (this ADR says *how*).
- **ADR-084** — OpenRegister publishes that surface as an interface. Rule 1's
  type-hint is that interface, and the rollout is blocked without it.
- **gate-7 `no-admin-idor`**, Pattern 2b — `.github#451`, `#452`.
