---
name: hydra-gate-listener-work-placement
description: Detect listeners registered on a POST object event (ObjectCreatedEvent / ObjectUpdatedEvent / ObjectDeletedEvent) that do real work synchronously — outbound I/O, a write, or an unbounded findAll() — without routing through ListenerDeferralService and without a reason-bearing `@listener-placement inline {category} — {reason}` on the handler method. A post-`*ed` listener cannot influence the write it observes, so every millisecond it spends is pure latency charged to the user's request. ADR-078. Diff-scoped per ADR-020 so the fleet's existing backlog never blocks an unrelated PR. Gate 61 in run-hydra-gates.sh.
metadata:
  category: Hydra pipeline gate
  tags: [hydra, mechanical-gate, performance, adr-078, adr-020, object-events]
---

## Purpose

The `*ing` / `*ed` suffix on an OpenRegister object event already encodes the
synchronous/asynchronous line, and until this gate nothing enforced it:

- **`*ing` (pre)** — `ObjectCreatingEvent`, `ObjectUpdatingEvent`,
  `ObjectDeletingEvent`. The write has not happened. A listener here MAY veto or
  mutate, so it MUST run synchronously. This gate does not touch them.
- **`*ed` (post)** — `ObjectCreatedEvent`, `ObjectUpdatedEvent`,
  `ObjectDeletedEvent`. The write is done. Nothing the listener does can change
  it. Any real work it performs is latency the user pays for a result they have
  already earned.

ADR-078's rule: **post-`*ed` work is asynchronous by default.** Synchronous
placement is an exception that must be named and justified.

## What FAILS

A post-event handler that does any of the following, AND neither defers nor
carries a valid annotation:

| Signal | Matched by | Why it fails |
|---|---|---|
| **outbound I/O** | `->newClient(`, `IClientService`, `IMailer`, `->createMessage(`, `curl_*(`, `file_get_contents('http…')` | the remote's latency becomes the user's latency, and the remote's outage becomes the user's failed write |
| **write** | `->saveObject(`, `->insert(`, `->update(` | a second write nested inside the first one's request |
| **unbounded query** | `->findAll(` with no `limit` in the call | the `OpenRegisterFlowResolver` failure mode — every flow object listed and rendered on every object write, just to ask "is any flow wired to this event?" |

`__construct` is deliberately skipped. A listener that merely *injects*
`IClientService` is not doing I/O; only the body that reaches the network is.

Signals named only in a comment are not findings — comments are stripped first.

## The two ways to pass

### 1. Defer (preferred)

Route the work through `ListenerDeferralService::defer()`. The gate looks for
the class name and a `->defer(` call in the same listener.

**The deferral MUST carry the acting user.** A background job has no session. A
deferred listener that does not forward the actor runs, throws nothing, logs
nothing, produces zero effects and reports success — a flawless no-op.
`ListenerDeferralService` exists specifically to carry the actor through; do not
hand-roll a `IJobList::add()` and assume the job inherits a user.

### 2. Annotate the handler

```php
/**
 * @listener-placement inline sapi-memory — SubscriptionService::pushEvent stores
 *  via apcu_store, and APCu is per-SAPI; a cron worker writes a different
 *  segment than the SSE reader, so deferring does not delay this listener, it
 *  silently breaks it.
 */
public function handleObjectCreated(ObjectCreatedEvent $event): void
```

The annotation goes on the **handler method**, in the docblock directly above
it. A reason that wraps onto the next docblock line still counts.

## The four CLOSED categories (ADR-078 D2)

| Category | Meaning | Fleet example |
|---|---|---|
| `realtime` | the listener *is* the latency channel; deferring it defeats its purpose | `NotifyPushListener` |
| `sapi-memory` | state lives in per-SAPI shared memory; a cron worker writes a different segment | `GraphQLSubscriptionListener` → `SubscriptionService::pushEvent()` → `apcu_store()` |
| `cheap-bounded` | one bounded statement; a job row + cron round-trip costs more than the work | `ObjectMetricsListener` (single fail-soft INSERT) |
| `correctness` | delayed execution is not merely late, it is wrong | `NotificationDedupePruneListener` — a prune landing *after* a same-UUID re-create wipes freshly-armed state |

The set is **closed**. A fifth category needs an ADR-078 amendment, not a new
string in a docblock. `@listener-placement inline performance` fails.

Three annotation shapes all FAIL, each with its own message:

- **bare** — `@listener-placement inline` with nothing after it
- **bad category** — a word outside the four
- **no reason** — a valid category with no free text following it

Same auditable shape as gate 16's `@spec exclude <reason>` and gate 19's
`@e2e exclude <reason>`: the escape hatch is visible, not silent.

## Diff scoping (ADR-020)

A registration is checked **only** when the PR touched the listener's own file,
or when the PR added/modified that registration's own lines in
`lib/AppInfo/**.php`. Touching `Application.php` for an unrelated reason does
not re-open the backlog.

The helper **fails closed** on an unresolvable base ref. An unresolvable base
yields an empty changed-line set, every registration falls out of scope, and the
gate would report PASS having inspected nothing — indistinguishable from a
genuinely clean PR. It tries `origin/HEAD` first (repos on `main` rather than
`development`), then refuses.

## Registration dialects parsed

All four live fleet shapes are recognised. Missing any of them scores an app
ZERO, which reads exactly like compliance:

```php
// positional
$context->registerEventListener(ObjectCreatedEvent::class, FooListener::class);

// NAMED arguments — procest, shillinq and pipelinq use only this form.
// A positional-only regex returns ZERO for all three.
$context->registerEventListener(
    event: ObjectCreatedEvent::class,
    listener: FooListener::class
);

// raw dispatcher (the "OpenRegister absent" fallback branch)
$dispatcher->addServiceListener(ObjectCreatedEvent::class, FooListener::class);

// app-local wrapper + filtered subscription
$this->registerFilteredObjectListener(event: $event, listener: FooListener::class);
```

An event arriving through a **variable** (zaakafhandelapp loops one listener over
six events from a class constant) is attributed to every post event the file
names statically. Reading only literal arguments scores that app zero.

Filtered subscription does **not** exempt a listener. Filtering removes wakeups;
it does not make the work asynchronous when the filter matches.

## Check

```bash
# Via the runner (diff-scoped, the pipeline path):
./scripts/run-hydra-gates.sh [--base origin/development] [app-dir]
# gate-61 line: [gate-61] listener-work-placement: PASS | FAIL — N post-event listener(s) …

# Direct, diff-scoped:
python3 scripts/lib/check_listener_placement.py <app-dir> --base origin/development

# Audit mode — every registration, ignoring the diff. Use for the fleet
# work-list, never for PR gating.
python3 scripts/lib/check_listener_placement.py <app-dir> --all
```

Per-finding detail lands in `/tmp/hydra-gate-listener-work-placement.log`.

## Fix action

1. **Move the work off the request.** Inject `ListenerDeferralService` and call
   `->defer(...)`, forwarding the acting user. This is the answer for almost
   every finding — a post-`*ed` listener that sends mail, calls a remote, or
   writes another object has no reason to make the user wait.
2. **Bound the query.** An unbounded `findAll()` on the write path is the
   `OpenRegisterFlowResolver` bug. Pass a `limit`, or better, ask the narrow
   question directly instead of listing everything and filtering in PHP.
3. **Genuinely cannot be deferred?** Add
   `@listener-placement inline <category> — <reason>` on the handler, naming one
   of the four categories and stating the specific mechanism. "It's fast" is not
   a reason; `sapi-memory` with the APCu explanation is.

## Verifying the fix — a positive control is MANDATORY

The single most common way a listener conversion is declared done and is not:
asserting the handler **returns early for an unrelated schema**. That assertion
passes identically against a listener that does nothing at all — a listener that
was never registered, whose app is disabled, or whose deferred job silently
no-ops for want of an actor.

This is not hypothetical. **74 listeners across the fleet have never run**
(scholiq 42/43, shillinq 19/19) while every existing test and gate stayed green.

So: prove the handler runs and produces its effect for a **matching** input
before you assert anything about the non-matching one.

"Mounted" ≠ "enabled" ≠ "running". Planix was mounted with a correct checkout
and still inert, because the app was disabled.

## Known limits — stated so they are not mistaken for coverage

- **The gate is a heuristic, not a proof.** It sees three signal classes. A
  post-event handler that burns 400 ms in pure CPU passes.
- **Roughly half the fleet's listeners cannot be statically declared.** Their
  register/schema interest comes from runtime config or an admin UI, so no
  registration-site declaration can be written for them.
- **`ObjectUpdatingEvent` has no `getObject()`** — the only object event without
  it. Any narrowing proxy fail-opens on it, so narrowing that event is INERT.
- **Registration-site declarations must be made in `boot()`, not `register()`.**
  `Coordinator::registerApps()` enables each app's autoloader immediately before
  that app's own `register()`, and openregister is index 51 of 92 — every app
  earlier in the list sees `class_exists() === false` and silently falls back to
  unfiltered. This silently no-op'd 7 conversions.

## ADR references

- **ADR-078** — object-event listener work placement (this gate's source).
- **ADR-076** — the predecessor: setup work off the per-request path. Its Rule 5
  (a cheap-looking predicate MUST NOT reach an expensive aggregate) is the
  ancestor of the `OpenRegisterFlowResolver` finding.
- **ADR-020** — gates scope to the PR diff, not the whole repo.
