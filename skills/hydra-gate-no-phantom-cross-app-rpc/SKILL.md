---
name: hydra-gate-no-phantom-cross-app-rpc
description: Detect phantom cross-app calls — ADR-041, two sub-cases. (1) Phantom cross-app RPC — one Conduction app invoking another app's business action through APIs that do not exist. The OpenRegister integration registry (ADR-019) is a render/link registry, NOT an inter-app command bus; it has no `getLeaf` and no `IntegrationService` offering `call('decidesk', ...)`. Such calls always throw → are caught → return null → the delegation silently never happens (fail-closed no-op); cross-app commands MUST use the ADR-041 IEventDispatcher event recipe. (2) Phantom foundation call — a leaf calling a REMOVED/forbidden OpenRegister public method (the real `ObjectService::publish()` incident — opencatalogi called an OR method the deprecate-published-metadata change deleted; passed every gate, died at runtime). Enforced by a curated denylist now, structured to consume OR's public-API contract once it ships. Observed 2026-06-15 across decidesk/docudesk/shillinq/procest/softwarecatalog delegation. Gate-27 in run-hydra-gates.sh.
metadata:
  category: Hydra pipeline gate
  tags: [hydra, mechanical-gate, cross-app, architecture, adr-041]
---

## Purpose

A fleet audit (2026-06-15) found that *every* cross-app delegation built to date was a phantom no-op: it called APIs that do not exist —
`$registry->getLeaf('decidesk')->createDecision(...)`, `$registry->call('docudesk', 'createSigningRequest', ...)`, or a server-side `IClientService` POST to a sibling app's `#[NoAdminRequired]` endpoint (401, no session). Each was wrapped in `catch (\Throwable) { return null; }`, so it **failed closed** (safe) but **never reached the target app**. The feature silently did nothing.

**ADR-041** is the rule: cross-app *commands* use typed `IEventDispatcher` events, not the integration registry, not HTTP, not cross-container service resolution. This gate makes that enforceable.

## What it flags (diff-scoped, ADR-020)

### Sub-case 1 — phantom cross-app *command* RPC

- **Rule A** — `->getLeaf(` / `::getLeaf(` / `.getLeaf(`. The integration registry (`IntegrationRegistry`) has no `getLeaf` method anywhere in the fleet — every match is a phantom command dispatch.
- **Rule B** — `->call('<fleetAppId>', ...)` where the **first positional argument is a quoted fleet app id** (decidesk, docudesk, shillinq, …). The real external dispatcher (`ExternalIntegrationRouter::call(IntegrationProvider $provider, ...)`) passes an *object* first, so Integriq external-source dispatch is **not** matched.
- **Rule C** — a reference to the non-existent FQN `OCA\OpenRegister\Service\IntegrationService`. App-local `*IntegrationService` classes (`StufRequestIntegrationService`, `ShillinqIntegrationService`, …) and the real `OCA\OpenRegister\Service\Integration\*` classes are **not** matched (the rule keys on the exact bogus segment).
- **Rule D** — a server-side `IClientService` `->post(`/`->get(` to a **sibling app's** `linkToRoute('<app>.…')` used as RPC, with **no** session-forwarding marker (`Cookie` / `OCS-APIRequest` / `requesttoken` / `allow_local_address`). Session-forwarding in-cluster delegation is RBAC-respecting and is **not** flagged.

### Sub-case 2 — phantom *foundation* call (removed/forbidden OR method)

- **Rule E** — a leaf calling a public OpenRegister method that has been **removed** (or forbidden). This is the real `ObjectService->publish()` incident: opencatalogi called an OR method the deprecate-published-metadata change deleted; every gate stayed green and it only died at runtime. Two halves:
  - **Now (active, hard-fail):** a curated **denylist** (`OR_REMOVED_METHODS` in the check) of known-removed OR public methods, seeded with the deprecate-published-metadata removals — `ObjectService::publish` / `depublish` and `ObjectEntity::getPublished` / `getDepublished` / `setPublished` / `setDepublished`. A `->publish(` / `->getPublished(` style call whose name is on the denylist fails the gate → *the method was removed from OpenRegister; use the RBAC `publicatiedatum` model* (anon publication = `publicatiedatum<=$now` + public group). These methods are genuinely gone, so any hit is a real runtime bug. Normal OR calls (`saveObject` / `find` / `searchObjects`) pass.
  - **Forward (pass-with-warning):** structured to consume OpenRegister's **public-API contract** (the ADR-041 contract idea, folded in) once it is published. When the contract artifact exists (pointed at by `HYDRA_OR_PUBLIC_API_CONTRACT`), `check_against_or_contract()` validates **all** OR calls against it; any method not in the contract emits a **non-blocking stderr warning** (never counted by the wrapper). Until the contract ships, this half is inert, so the denylist is the active rule and the gate never breaks CI fleet-wide.

## How to fix (the ADR-041 cross-app command recipe)

Replace the phantom call with a typed event:

1. The **target** app defines a public `XxxRequestedEvent` (`OCA\<App>\Event\`, extends `OCP\EventDispatcher\Event`) carrying provenance (`sourceApp`, subject `register`/`schema`/`id`, `externalReference`, `correlationId`), a `payload`, and a **synchronous result slot** (`setResultId`/`getResultId`, `setHandled`/`isHandled`). It registers an `IEventListener` that performs the action through its own services and writes the result slot. For async outcomes it dispatches an `XxxConcludedEvent`.
2. The **consumer** `class_exists()`-guards the event FQCN (**fail closed** — throw, never auto-approve — if the target app is absent), `dispatchTyped()`, reads `isHandled()`/`getResultId()`, and stores the reference. A conclusion listener filters by `getSourceApp() === '<self>'`, keeps the consequence **local + idempotent**, and never advances state on an absent/non-terminal outcome.

See ADR-041 (`hydra/openspec/architecture/adr-041-cross-app-commands-via-events.md`) for the full contract, and Decidiq `DecisionRequestedEvent`/Filinq `DocumentSigningRequestedEvent` for reference implementations.

### How to fix a phantom foundation call (Rule E)

The OR method you are calling no longer exists. Do **not** re-add it. For the seeded `publish`/`setPublished` family: anonymous publication is the **RBAC** model — set `publicatiedatum<=$now` on the object and grant the public group read on the schema; OpenRegister exposes the object to anon consumers via `searchObjects()` with the RBAC predicate. Replace the removed accessor with the corresponding metadata field write through `saveObject()`. When a method appears here that is genuinely still on OR's surface, the denylist is wrong — fix the denylist, not the leaf. When the OR public-API contract ships, point `HYDRA_OR_PUBLIC_API_CONTRACT` at it so the forward half can catch the next removal automatically.

## When invoked

By the builder before push (Rule 0b), by the reviewer as part of the mandatory mechanical block, and by the fixer during a retry. Single source of truth: `scripts/lib/check_phantom_cross_app_rpc.py`, wired as gate-27 in `scripts/run-hydra-gates.sh`.
