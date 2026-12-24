# ADR-041: Cross-App Commands via Events; the Integration-Registry / Reference-Provider Boundary

> **Keeps ADR-041; a second document shared this number until 2026-08-26.**
> [Universal In-App Editing via OpenBuild](adr-101-universal-in-app-editing.md) also claimed `ADR-041` and is now **ADR-101**. This document keeps
> the number because the fleet's citations of "ADR-041" overwhelmingly mean it.
> A pre-2026-08-26 citation reading "ADR-041" may still intend ADR-101 — check the
> surrounding sentence.

## Status

Proposed (2026-06-15)

The event mechanism this ADR ratifies is **already shipped** fleet-wide (decidesk + docudesk event contracts and their consumers — see *Consequences*). This ADR records the decision so the pattern is the sanctioned standard rather than an off-pattern hack, and so the integration registry is not mis-used as a cross-app RPC bus again.

> **Amended 2026-07-25 by [ADR-066](adr-066-cross-app-leaf-registration.md).** The
> "Deferred open question" moratorium below (do not extend the OR registry with
> cross-app contribution) is lifted **narrowly**: sibling apps MAY contribute
> leaf providers via the typed collect-event `RegisterLeafProvidersEvent`, for
> **render surfaces and app-local read/append data providers only**. The
> render-and-read boundary carries no verb, so everything else in this ADR — the
> typed-event command mechanism and gate-27's ban on the registry as an RPC bus —
> stands unchanged. See ADR-066 for the collect-vs-command distinction.

## Date

2026-06-15

## Context

A fleet-wide audit found that **every cross-app delegation built to date was a phantom no-op**. Apps that needed to hand work to another Conduction app — procest/softwarecatalog raising a decision in **decidesk**, shillinq requesting a signature from **docudesk** — were calling APIs that do not exist:

- `OCA\OpenRegister\Service\IntegrationService::getLeaf(name: 'decidesk')` — no such class/method;
- `$registry->call('decidesk', 'createDecision', [...])` — `$registry` was a phantom parameter, no `call()` exists;
- a server-side `IClientService` POST to decidesk's `#[NoAdminRequired]` REST endpoint — which 401s because a server-to-server HTTP call carries no user session.

Every path was wrapped in `catch (\Throwable) { return null; }`, so the delegation **failed closed** (safe — it never auto-approved) but **never actually reached the target app**. The features silently did nothing.

**Root cause: there was no canonical cross-app _command_ mechanism**, so authors reached for the nearest-looking abstraction — OpenRegister's "integration registry" (the *leaf* system, ADR-019) — and invented methods on it.

### What the integration registry actually is

Per **ADR-019**, the integration registry is the canonical mechanism for declaring *"things that can be linked to or rendered alongside an OpenRegister object"* (files, notes, tasks, calendar, contacts, deck cards, …). Each integration is a **leaf**: a vertical slice with a PHP `OCA\OpenRegister\Service\Integration\IntegrationProvider` and a paired frontend tab/widget.

The provider contract is **full CRUD** — `list / get / create / update / delete` (+ `health`, metadata, `getRequiredApp`, `getStorageStrategy: local|external`, `getOpenConnectorSource`, `authRequirements`) — scoped to `(register, schema, objectId)`. Providers are resolved by id via `IntegrationRegistry::get(string $id): ?IntegrationProvider`. **External** (non-NC) leaves dispatch via `ExternalIntegrationRouter::call()` → Integriq's `CallService` (HTTP to the external service).

Two facts make it the *wrong tool* for cross-app commands:

1. **It is OpenRegister-internal.** Every provider is registered inside OpenRegister's own `Application::boot()` (`addProvider(...)`). There is **no event, hook, or DI mechanism for a sibling NC app to contribute a leaf**. Non-NC services can be leaves (via Integriq); sibling Conduction apps cannot. The `getStorageStrategy()` enum has `local` (data in OR) and `external` (Integriq HTTP) but no *"local to another NC app"*.
2. **A provider registry answers "give me all the X providers" (collect), not "do this one thing in app Y" (command).** Even its `create()` is "create an entity *linked to this OR object*," synchronous, with no model for a deferred outcome.

### What conflated the issue

Two distinct concerns were merged under "integration":

| Concern | Example | NC-native mechanism |
|---|---|---|
| **Render a linked thing** (read) | show the decision/contract/file on this object | `OCP\Collaboration\Reference\IReferenceProvider` — **cross-app by design** (`IRegistrationContext::registerReferenceProvider()`; `matchReference`→`resolveReference`→`IReference`; caching; `RenderReferenceEvent`) |
| **Invoke an action in another app** (command) | "raise a decision", "create a signing request" | **none** — NC has no cross-app command/RPC bus; the idiom is **typed `IEventDispatcher` events** |

Nextcloud's `GetTaskProcessingProvidersEvent` is sometimes cited as a "collect providers cross-app" precedent — but it collects `OCP\TaskProcessing\IProvider` (AI task-type descriptors: `getTaskTypeId`, I/O shapes, runtime), an entirely different domain; it cannot carry an `IntegrationProvider` and must not be reused or copied for this.

## Decision

1. **Cross-app commands use typed `IEventDispatcher` events** — not the integration registry, not server-side HTTP, not cross-container service resolution. The pattern:
   - The **target** (producer) app defines a public `XxxRequestedEvent` in its own `OCA\<App>\Event\` namespace (extends `OCP\EventDispatcher\Event`) carrying **provenance** (`sourceApp`, `subjectRegister`, `subjectSchema`, `subjectId`, `subjectLabel`, `externalReference`, `correlationId`), a `payload`, and a **synchronous result slot** (`setResultId(string)`/`getResultId(): ?string`, `setHandled(bool)`/`isHandled(): bool`).
   - The target registers an `IEventListener` that performs the action through **its own services** and writes the result slot. Because the listener runs in the target app's DI context, this resolves the cross-container problem cleanly.
   - For long-running/async work, the target defines and dispatches an `XxxConcludedEvent` (provenance + outcome envelope) when the work reaches a terminal state, **gated to provenance-carrying requests only**. Consumers register a listener that projects the outcome onto their domain record.
   - **Consumers** MUST `class_exists()`-guard the target event FQCN (**fail closed** — throw, never auto-approve — when the target app is absent), `dispatchTyped()`, read the result slot, and store the returned reference. Conclusion listeners MUST filter by `getSourceApp() === '<self>'`, keep the side-effect/consequence **local and idempotent**, and never advance state on a non-terminal/absent outcome.

2. **The OpenRegister integration registry / leaf system is NOT a cross-app RPC bus.** `IntegrationRegistry::get()` + provider CRUD model *entities linked to an OR object* and MUST NOT be used to invoke business actions in sibling apps. The patterns `->getLeaf(...)`, `$registry->call('<appId>', ...)`, and "resolve an OR integration service then call a sibling app's verb" are forbidden.

### Removed-foundation-method calls (the gate's second sub-case)

The cross-app *command* problem above (one leaf invoking another leaf's verb) has a sibling: a leaf calling a **removed or forbidden public method on the foundation (OpenRegister) itself**. Same failure signature — the call passes every static gate and only fatals at runtime. The real incident: opencatalogi called `ObjectService->publish()`, an OR method the *deprecate-published-metadata* change had deleted; the build stayed green and it died in production. ADR-041's principle is the same one that bans the registry-as-RPC pattern: **there is one foundation, and leaves speak to it only through its real, current public surface.** A call to a method the foundation no longer exposes is a phantom foundation call.

Gate-27 therefore enforces a **second sub-case** alongside the cross-app-RPC rules, in two halves:

1. **Now — a curated denylist (hard fail).** A maintained list of known-removed/forbidden OR public methods, seeded with the *deprecate-published-metadata* removals: `ObjectService::publish` / `depublish` and `ObjectEntity::getPublished` / `getDepublished` / `setPublished` / `setDepublished`. Any leaf calling one fails the gate with the guidance *the method was removed from OpenRegister; use the RBAC `publicatiedatum` model* (anonymous publication is `publicatiedatum<=$now` + the public group, not a `setPublished` flag). These methods are genuinely gone, so any hit is a real bug; normal OR calls (`saveObject` / `find` / `searchObjects`) pass untouched.
2. **Forward — the OpenRegister public-API contract (pass-with-warning).** The check is structured to consume a machine-readable OR public-API contract once OpenRegister publishes one: when the artifact exists, **every** OR call is validated against it, catching the next removal automatically. Until then this half emits only non-blocking warnings, so it never breaks CI fleet-wide and the denylist is the active rule. This folds the "publish a contract and check against it" idea into ADR-041 rather than a separate ADR.

This is an *addition* to the gate, not a change to the events framing: cross-app *commands* still use the typed `IEventDispatcher` event recipe in point 1; the foundation-call rule only governs how leaves call OpenRegister.

3. **Cross-app rendering of linked things SHOULD align with NC's native `IReferenceProvider`** (cross-app by design) rather than growing a bespoke cross-app provider-contribution mechanism on the OR registry. The OR registry keeps its bespoke layer only for the **CRUD-over-linked-entities it genuinely adds beyond read-only references**. Whether and how it converges with `IReferenceProvider` is deferred to a dedicated investigation (see the implementation plan accompanying this ADR).

4. **Do not reuse `GetTaskProcessingProvidersEvent`, and do not mirror it** into a bespoke `RegisterIntegrationProvidersEvent` *for delegation*. Provider-collection is the wrong shape for a command.

## Consequences

- The events already shipped are the **sanctioned standard**, not a stopgap: decidesk `DecisionRequestedEvent`/`DecisionConcludedEvent` (+ consumers softwarecatalog, shillinq, procest) and docudesk `DocumentSigningRequestedEvent`/`SigningConcludedEvent` (+ shillinq).
- A new **hydra mechanical gate** (gate-27, `no-phantom-cross-app-rpc`) forbids the phantom pattern (`getLeaf`, `$registry->call('<app>', …)`, server-side `IClientService` POST to a sibling app's `#[NoAdminRequired]` route used as RPC) so it cannot recur. The same gate also enforces the **removed-foundation-method** sub-case above — a denylist of known-removed OR public methods now, the OR public-API contract once it ships.
- An app that wants to be *callable* by other apps exposes a typed `*RequestedEvent` contract documented in its openspec — not a REST endpoint or a registry leaf.
- The events are per-app bespoke contracts; the provenance + result-slot boilerplate repeats. This ADR standardizes the **shape**; a shared interface/trait may be extracted later if churn warrants — explicitly **not** a shared cross-app service.
- **Deferred open question:** OR integration-registry ↔ `IReferenceProvider` convergence (own investigation change). Until decided, do not extend the OR registry with cross-app contribution. **[Amended 2026-07-25 by [ADR-066](adr-066-cross-app-leaf-registration.md): the "do not extend with cross-app contribution" hold is lifted narrowly for render-surface + app-local read/append data providers via `RegisterLeafProvidersEvent`; the `IReferenceProvider` convergence question itself stays open.]**
- **Adjacent finding (out of scope, flagged):** the fleet `NamedParametersSniff` (ADR-039) enforces named-argument style for `OC*` calls, but Nextcloud interface parameter names frequently differ from the obvious name (`IConfig::getAppValue` takes `$appName`, not `$app`), so named-arg calls like `getAppValue(app: …)` throw `Unknown named parameter` at runtime — a class of fatal seen during this work. The sniff's interaction with OCP signatures should be revisited separately.

## Alternatives considered

- **Reuse `GetTaskProcessingProvidersEvent`** — rejected: AI-task-descriptor domain; wrong contract; semantic abuse that breaks on NC validation/upgrade.
- **Bespoke `RegisterIntegrationProvidersEvent` so sibling apps register leaves** — rejected: over-engineered; conflates render with command; reinvents `IReferenceProvider`; a provider registry is the wrong shape for a command.
- **Internal HTTP/OCS to the target's REST endpoint** — rejected: the endpoints are `#[NoAdminRequired]`/session-bound, so server-side calls 401; needs a service account/shared secret; adds cross-instance failure modes for a same-instance call.
- **Cross-app service resolution (`\OC::$server->get(TargetService::class)`)** — rejected: couples the consumer to the target's class + DI graph; brittle across app DI containers; no clean fail-soft when the target is absent.
- **Leave delegation as a fail-closed no-op** — rejected: the features must function.

## Related

- ADR-019 — Integration registry (the leaf system) — *bounded* by this ADR.
- ADR-022 — Apps consume OpenRegister abstractions — this ADR clarifies that *commands* are the exception: they consume an event contract on the target, not an OR abstraction.
- ADR-031 — Schema-declarative business logic (the consequence/projection stays in the consumer).
- Nextcloud `OCP\Collaboration\Reference\IReferenceProvider` + `IRegistrationContext::registerReferenceProvider()`; `OCP\EventDispatcher\IEventDispatcher`.
