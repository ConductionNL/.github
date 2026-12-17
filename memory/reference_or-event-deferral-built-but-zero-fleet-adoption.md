---
name: or-event-deferral-built-but-zero-fleet-adoption
description: "OR's async listener-deferral contract is fully built (17/17 tasks, lib/Service/Deferral/) but only 3 openregister listeners use it and ZERO of the 63 cross-app listeners do — 84 listeners wake on every object write fleet-wide"
metadata:
  node_type: memory
  type: reference
  originSessionId: 700ce1db-96d9-43fd-9654-6072c78f51cd
  modified: 2026-07-30T21:59:17.319Z
  hub: or-gotchas
  visibility: public
---

Measured 2026-07-30 while chasing `mm:EVENT-DISPATCH` (147–248 ms of every
object write, the largest remaining cost after
[[or-update-delete-unscoped-uuid-lookups]]).

## 🔑🔥 The async mechanism ALREADY EXISTS — adoption is the gap

`openspec/changes/actor-forwarded-listener-jobs` is **17/17 tasks done and
implemented** (`lib/Service/Deferral/`: `ListenerDeferralService`,
`DeferredListenerContext`, `DeferredEntryObjectResolver`, plus
`BackgroundJob/ActorForwardedJob`). It is **not archived**, so it reads as
in-flight work — don't redesign it.

It solves the exact trap that made `DeferredObjectEventJob` a flawless no-op
earlier the same day: **a background job has no session**, so a naively deferred
listener misattributes the writer or silently changes RBAC scope. The contract
forwards the acting user + active organisation captured at dispatch time.

Adoption:

    ListenerDeferralService users : 3 listeners, ALL in openregister
      AggregationThresholdListener, TranslationProjectionListener,
      AnnotationNotificationListener
    cross-app listeners using it  : 0 of 63

## The fan-out (verified inventory, `*/lib/AppInfo/Application.php`)

149 registrations on object lifecycle events, **84 distinct listeners**,
15 apps: openregister 51, procest 16, shillinq 15, pipelinq 13, scholiq 10,
openbuild 8, softwarecatalog 7, opencatalogi 6, decidesk 6, zaakafhandelapp 5,
docudesk 4, planix 3, hermiq 3, petstore 1, hrmq 1.

By event — this is the natural sync/async line:

    ObjectCreatedEvent   61  post -> async candidate
    ObjectUpdatedEvent   46  post -> async candidate
    ObjectDeletedEvent   27  post -> async candidate
    ObjectCreatingEvent  13  PRE  -> MUST stay sync (can veto/mutate)
    ObjectDeletingEvent   2  PRE  -> MUST stay sync

134 of 149 are post-events. 🔑 The `*ing`/`*ed` suffix already encodes the
distinction — nothing enforces it.

## 🔑🔥 Second, independent problem: no subscription filtering

Listeners are registered globally, so **every one wakes on every object write on
the instance** and self-filters. e.g. procest `BezwaarLifecycleListener` is
constructed and invoked when you create a larpingapp character, then bails on
`in_array($schemaSlug, self::RELEVANT_SCHEMAS)`. Async alone does not fix this —
it moves 84 wakeups off the request instead of removing them.

## ⚠️ "Faster than cron" — dev env cannot use the obvious trick

The dev `nextcloud` container is **Apache + mod_php**, NOT php-fpm, so
`fastcgi_finish_request()` **does not exist** there. Verified via
`apache2ctl -M` → `php_module (shared)`. (`function_exists()` under `occ` also
returns false, but that is the CLI SAPI and proves nothing — check the SAPI.)
docudesk `FolderBatchService.php:302` already guards it with `function_exists`
and degrades safely. Any post-response dispatch must be SAPI-tiered:
fpm → `fastcgi_finish_request`, litespeed → `litespeed_finish_request`,
mod_php → no clean equivalent.

## ⚠️ Counting listeners: named arguments break naive greps

Apps register with **named args** — `registerEventListener(event: X::class,
listener: Y::class)`. A positional-only regex returned 69 and showed procest,
shillinq, pipelinq as **zero**; a loose 2-line grep over-counted at 156. Correct
answer 149 needs a multiline regex accepting both forms. 🔑 when two counts
disagree, neither is evidence until reconciled.

## Not merged / status

- `or#2210` is an **ISSUE, not a PR** (flow engine has no atomic/conditional
  write) — nothing to merge. `or#2209` (e2e global-setup) merged 19:37.
