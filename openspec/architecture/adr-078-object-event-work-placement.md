# ADR-078: Post-Event Listener Work Is Asynchronous to the Write

- **Status**: Proposed
- **Date**: 2026-08-01
- **Applies to**: every Nextcloud app in the fleet that registers an
  OpenRegister object lifecycle listener

## Context

This is the direct follow-on to
[ADR-076 — Setup Work Belongs to Install, Upgrade or Cron](adr-076-request-lifecycle-work-placement.md).
ADR-076 moved *setup* work off the request path. The largest remaining item on
an OpenRegister object write is *post-event listener* work, and unlike setup
work it is not owned by one app: **149 registrations, 84 distinct listeners,
15 apps.**

### Measured, development instance, 2026-07-30

| Measurement | Value |
|---|---|
| `mm:EVENT-DISPATCH` per object write | n=32: min 42, median 133, p95 175, max 206 ms |
| Object write total, after ADR-076 work | ~250 ms (from 13,688 ms) |
| DI construction of all 21 OpenRegister listener classes | **< 1 ms total** (0.31 ms cold, worst ordering) |
| Handler bodies, one `ObjectCreatedEvent`, warm best-of-3 | 51.15 ms total |
| — `FlowTriggerListener` | 42.64 ms |
| — `ObjectChangeListener` | 3.82 ms |
| — `ObjectMetricsListener` | 2.30 ms |
| — `WebhookEventListener` | 1.08 ms |
| — `ActionListener` | 0.84 ms |
| — all remaining 16 classes combined | < 0.5 ms |
| `OpenRegisterFlowResolver::flowsForTrigger()` | 144 ms cold / 8–9 ms warm, **to return 1 flow** |

The construction figure is load-bearing. It rules out "too many listeners are
registered" as the explanation and points squarely at **handler bodies**, which
is what deferral addresses.

### Why the rule can be derived rather than chosen

A post-event has **no mutation and no veto surface**. `ObjectCreatedEvent`
exposes only `getObject()`; `ObjectUpdatedEvent` adds `getNewObject()` /
`getOldObject()`. Neither implements `StoppableEventInterface`. Any
`stopPropagation()` or `setModifiedData()` inside a post-event listener is
therefore **dead code** — the dispatcher never reads it.

Pre-events are the mirror image. `ObjectCreatingEvent` / `ObjectUpdatingEvent` /
`ObjectDeletingEvent` implement `StoppableEventInterface` and their listeners
mutate via `setObject()`. 15 of the 149 registrations are pre-events.

So the `*ing` / `*ed` naming already encodes the rule. This ADR writes it down
so it is enforceable rather than aspirational.

### The second defect: every listener wakes for every write

Async placement moves a wake-up off the request. It does not remove it. All 84
listeners are registered **globally** and are constructed and invoked on every
object write instance-wide, then self-filter — ProCest's
`BezwaarLifecycleListener::handle()` runs when you create a LarpingApp character
and bails on `in_array($schemaSlug, self::RELEVANT_SCHEMAS)`.

`OpenRegisterFlowResolver::flowsForTrigger()` is the same defect one layer down:
an unfiltered, unlimited, fully rendered `findAll()` of every flow object on
every write, filtered afterwards in PHP. Both are "ask for everything, then
discard", and both are the object-event instance of **ADR-076 Rule 5** — a
cheap-looking predicate MUST NOT reach an expensive aggregate.

## Decision

Object lifecycle listener work is placed by **what the event can still
influence**, not by what is convenient to call from the handler:

| Event shape | Can it veto or mutate? | Where the work goes |
|---|---|---|
| `*ing` pre-event (`ObjectCreatingEvent`, `ObjectUpdatingEvent`, `ObjectDeletingEvent`) | yes — `StoppableEventInterface` + `setObject()` | **synchronous, always**; never deferrable |
| `*ed` post-event (`ObjectCreatedEvent`, `ObjectUpdatedEvent`, `ObjectDeletedEvent`) | no | **asynchronous by default**, via `ListenerDeferralService` |
| `*ed` post-event matching a named exception category | no | synchronous, with a reason-bearing annotation |
| work that only some registers/schemas need | — | declared at the **registration site**, so the listener is never constructed |

### Rules

1. **Post-event (`*ed`) listener work MUST be asynchronous by default.** It
   routes through `ListenerDeferralService`. A post-event listener cannot change
   the outcome of the write, so the only reason to run it inside the write's
   request is the latency of its *own* effect — which is Rule 3.

2. **Pre-event (`*ing`) listener work MUST stay synchronous.** These listeners
   veto or mutate; deferring one does not delay it, it removes its effect
   entirely. There is no exception and no annotation for this case.

3. **Synchronous execution of a post-event listener is a CLOSED set of four
   categories**, and the category MUST be named in a reason-bearing annotation
   on the **handler method**:

   ```php
   /** @listener-placement inline sapi-memory — SubscriptionService::pushEvent stores via apcu_store; a cron SAPI writes a different segment */
   ```

   | Category | Why inline | Canonical example |
   |---|---|---|
   | `realtime` | the listener *is* the latency channel; deferring it defeats its purpose | `NotifyPushListener` (also holds per-request static state — `self::$seen`, `$batchMode`, `$batchedCollections` — whose semantics assume one request lifetime) |
   | `sapi-memory` | state lives in per-SAPI shared memory; a cron worker writes a different segment | `GraphQLSubscriptionListener` → `SubscriptionService::pushEvent()` uses `apcu_store()` (`openregister/lib/Service/SubscriptionService.php:122`) |
   | `cheap-bounded` | one bounded statement; a job row + cron round-trip costs more than the work | `ObjectMetricsListener` (single fail-soft INSERT), `AggregationCacheInvalidationListener` (1 cache get + 1 set) |
   | `correctness` | delayed execution is not merely late, it is wrong | `NotificationDedupePruneListener` — a prune landing *after* a same-UUID re-create wipes freshly-armed state |

   A bare `@listener-placement inline` with no category, or with a category
   outside this set, or with no free text after it, is a FAIL. This is the same
   shape as `@spec exclude <reason>` and `@e2e exclude <reason>`: the escape
   hatch is auditable, not silent.

   "Defer if slow" was considered and rejected — the `sapi-memory` case is fast
   *and* undeferrable, so speed is the wrong axis. "Defer unless the author opts
   out" was rejected because an opt-out with no stated reason is
   indistinguishable from an oversight.

4. **A listener SHOULD declare, at its registration site, the registers and
   schemas it reacts to**, and the dispatcher MUST NOT construct or invoke a
   listener whose declaration excludes the event's schema. Deferral converts
   51 ms of request time into 51 ms of cron time plus a job row; filtering
   converts it into *nothing*. This is the larger win of the two.

5. **The declaring call MUST be made from `boot()`, not `register()`.**
   `Coordinator::registerApps()` enables each app's autoloader immediately
   before calling that app's `register()`. On the development instance
   OpenRegister is index 51 of 92 enabled apps (verified 2026-08-01), so the
   51 apps that register before it observe `class_exists(...) === false` for
   every OpenRegister symbol and **silently fall back to an undeclared, global
   registration**. The failure is order-dependent, produces no error, and
   presents as "filtering does not work for some apps". `boot()` runs after all
   `register()` calls, so it is order-independent on every entry path — web,
   cron and `occ`.

6. **Any deferred path MUST carry the acting user.** A background job has no
   session. A deferred listener that reads the current user gets nothing,
   performs a permission-scoped read that returns empty, and **reports success**
   — a flawless no-op. The acting user is captured at dispatch and re-established
   in the job; this is the existing `ListenerDeferralService` /
   `ActorForwardedJob` contract, not something each app re-invents.

7. **Deferred handlers MUST re-check existence before acting.** Delivery is
   at-least-once and ordering against the write is not guaranteed, so a deferred
   delete handler can land after the same UUID was re-created. This is the
   `DeferredEntryObjectResolver` contract, and it is why
   `NotificationDedupePruneListener` is a `correctness` exception rather than a
   deferral candidate.

8. **An app MUST NOT assume post-response dispatch is available.** The
   mechanism is tiered by SAPI and the tier MUST be detected from `PHP_SAPI` —
   a `function_exists()` probe run under `occ` measures the CLI SAPI and proves
   nothing about the web request path.

   | `PHP_SAPI` | Mechanism | Status |
   |---|---|---|
   | `fpm-fcgi` | `fastcgi_finish_request()` | supported |
   | `litespeed` | `litespeed_finish_request()` | supported |
   | `apache2handler` (mod_php) | — | **no clean equivalent; falls through to the cron carrier** |
   | `cli` / `cli-server` | — | not applicable; work runs inline or is enqueued |

   The development instance is Apache **mod_php** (`apache2ctl -M` reports
   `php_module (shared)`), so `fastcgi_finish_request()` does not exist in that
   process at all. Cron-carried is the contract; fpm/litespeed get an
   optimisation, not a different contract.

   The guard style is already precedented in the fleet:
   `docudesk/lib/Service/FolderBatchService.php:302` wraps the call in
   `function_exists('fastcgi_finish_request')` inside a
   `register_shutdown_function()` (line 299) and degrades safely when it is
   absent. That degradation path is the **required** behaviour, not a fallback
   of last resort — on mod_php the deferred work simply waits for cron, which is
   the contract everywhere else.

## Consequences

- **Post-event effects become eventually consistent**, bounded by the cron
  interval. Where that is unacceptable the answer is a Rule 3 category, not an
  undocumented inline handler. OpenRegister's `listenerDeferral=inline` kill
  switch restores synchronous behaviour instance-wide when the job system is
  unhealthy.

- **Deferring the wrong listener is silent.** This is the cautionary case and it
  is why Rule 3's `sapi-memory` category exists. `GraphQLSubscriptionListener`
  writes its state with `apcu_store()`. APCu is **per-SAPI**: the cron worker
  and the web workers hold different segments. Deferring it produces **zero
  errors** — the job is dispatched, it runs, `apcu_store()` returns success, and
  the SSE readers on the web SAPI simply never observe the event. Nothing logs,
  nothing throws, and every test that asserts "the handler ran" still passes.
  The listener is not delayed; it is **broken**. Per ADR-060, a green signal
  from a component that cannot produce the observable effect is not evidence.

- **Roughly half the fleet's listeners cannot be statically declared.** Rule 4
  is a `SHOULD`, not a `MUST`, for that reason. pipelinq (10), opencatalogi (4),
  softwarecatalog (3), hermiq (1) and others resolve their register/schema
  interest through runtime configuration or an admin UI, so there is no literal
  to declare at the registration site. This is a **structural ceiling on
  filtered subscription, not a backlog to burn down**, and it should not be
  reported as adoption debt.

- **Per-write cost stops growing with the number of installed apps.** The
  failure this ADR addresses is cumulative: each of the 149 registrations was
  individually cheap.

### Fleet adoption work-list — follow-on, not delivered by this ADR

Object lifecycle registration counts for the 14 non-OpenRegister apps.
Introducing the ADR does **not** convert these; each adoption is its own per-app
change, and gate 61 pulls them along incrementally because it is diff-scoped and
fires the next time an app touches a listener.

| App | Registrations | App | Registrations |
|---|---|---|---|
| procest | 16 | zaakafhandelapp | 5 |
| shillinq | 15 | docudesk | 4 |
| pipelinq | 13 | planix | 3 |
| scholiq | 10 | hermiq | 3 |
| openbuild | 8 | petstore | 1 |
| softwarecatalog | 7 | hrmq | 1 |
| opencatalogi | 6 | | |
| decidesk | 6 | | |

## Verification

Gate 61 `listener-work-placement`, following the gate-60 (ADR-077) pattern:
heavy analysis in `scripts/lib/check_listener_placement.py`, invoked from
`scripts/run-hydra-gates.sh`.

It flags a registration on `Object(Created|Updated|Deleted)Event` whose handler
body reaches outbound I/O (`IClient`, `IMailer`, `curl_*`), performs a write
(`saveObject`, `->insert(`, `->update(`), or issues an unbounded query
(`findAll(` with no `limit`), **without** either routing through
`ListenerDeferralService` or carrying a Rule 3 annotation naming one of the four
categories with free text after it.

**Diff-scoped per ADR-020**: only listener registrations and listener files the
PR touches are checked, so the 149-registration backlog never blocks an
unrelated PR.

Two properties the gate itself must have, both previously shipped wrong in this
project:

- It MUST be appended **at top level**, not inside an
  `if [ "${_FAILED}" -eq 0 ]` block. A gate that only runs when everything else
  passed is green-but-dead.
- It MUST be proven to **exit non-zero** against a listener known to violate the
  rule — not merely to print FAIL text on stdout. A gate whose failure never
  reaches `exit "${_FAILED}"` is the exact failure mode ADR-060 describes.

The `boot()`-versus-`register()` condition in Rule 5 is additionally checkable as
a static fact: a `class_exists()` guard on an OpenRegister symbol inside an app's
`register()` is always suspect, because the answer depends on alphabetical
position rather than on anything the app controls.
