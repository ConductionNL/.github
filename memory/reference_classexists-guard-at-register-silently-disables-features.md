---
name: classexists-guard-at-register-silently-disables-features
description: "A class_exists() feature-probe evaluated during an app's register() reports FALSE for a sibling app that is merely not loaded YET — the feature is silently lost for the whole request"
metadata:
  node_type: memory
  type: reference
  originSessionId: 6f0e84a1-f836-4222-bfb5-6bf24a251a75
  modified: 2026-07-28T08:15:21.241Z
  hub: or-gotchas
  visibility: public
---

🔥🔥 **`class_exists('\OCA\OtherApp\...')` inside `Application::register()` answers FALSE on a perfectly healthy instance**, because sibling apps are registered in an order that can put yours first and the other app's autoloader is not installed yet. The guard meant to make your app *resilient* to a missing dependency instead **silently disables the feature** — for every request, on every install.

**Proven** (openconnector#1076, 2026-07-28): openconnector's contributed flow nodes never registered. Instrumented the guard on a clean NC 34 + Postgres instance:

```
class_exists at register(): false        <- OpenRegister IS installed and enabled
```

Removing the guard: node catalog **10 → 12**, with `openconnector.source-call` and `openconnector.synchronization-run` present. Symptom before the fix: the leaves appeared in no palette, and a flow naming either type failed only when it **ran** (`FlowNodeRegistry::get()` throws) — never at author time.

🔑 **The guard is usually unnecessary anyway.** `$dispatcher->addServiceListener(eventName: \Other\Event::class, className: MyListener::class)`:
- `::class` resolves to a **string** and does **not** autoload,
- `addServiceListener()` is **lazy** — the listener is only constructed if the event actually fires, which requires the other app to be present *and dispatching*.

So registering unconditionally is both safe and correct: on an instance without the other app nothing dispatches, and the listener stays inert. That is exactly the resilience the guard was reaching for, achieved by doing nothing.

**If you genuinely need a runtime probe, do it in `boot()` or lazily inside the handler — never in `register()`.**

Same family as [[apphost-bootstrap-load-order-kills-listeners]] (load order killed ALL doriath listeners). Generalise: *any* registration-time feature-detect against a sibling app is suspect. Grep for `class_exists` in `AppInfo/Application.php` across the fleet.

🔑 **This class of bug is invisible to unit tests** — the registration path is mocked, so the guard always sees a present class. It needs a clean-install check, and ideally an e2e assertion against a node/registry catalog endpoint (openregister#2177 added `/api/flow/node-catalog` precisely so openregister#2178 could assert it).
