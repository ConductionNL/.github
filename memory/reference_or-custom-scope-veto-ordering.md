---
name: or-custom-scope-veto-ordering
description: OR PermissionHandler custom-scope listener veto was ordered AFTER the default-open 'authenticated' grant — so the veto was dead on exactly the unconfigured-schema case it exists for. Fixed by reordering (or#2025).
metadata:
  type: reference
  node_type: memory
  originSessionId: f584e432-3024-4494-9693-cc738874b5f4
  hub: or-gotchas
  visibility: public
---

**openregister `PermissionHandler::evaluatePermission()` — fixed 2026-07-17, or#2025 (landed development both forges).**

Custom action verbs (anything outside `CANONICAL_ACTIONS`, e.g. ZGW `besluit_nemen`) route through `CustomScopeEvaluatingEvent` — a consuming app votes `allow()`/`deny()` on a verb it owns. The dispatch sat **AFTER** the `'authenticated'` pseudo-group grant. For a schema with **no authorization block** that grant is **default-open** ⇒ returned `true` and short-circuited before any listener was consulted.

🔥 **Net: the veto was DEAD on exactly the unconfigured-schema case it exists for.** A listener voting `deny()` was silently ignored; the custom action was granted to any authenticated user. Classic [[orphaned-capability-defect-class]] — dispatched, wired, unit-tested, never reached on the live path. The test (`PermissionHandlerCustomScopeTest`, author 2026-07-16) proved it: both listener-voting tests failed with **zero events dispatched**.

**Fix:** move the custom-scope dispatch **above** the `'authenticated'` grant. Order is now `admin bypass → custom-verb listener vote → authenticated/default-open → delegation → per-group → public-inherit`. Admin bypass still precedes the veto (admins un-vetoable).

🔑 **Semantic:** a listener verdict now wins over BOTH default-open AND an explicit `authenticated` grant — **custom verbs only, and only when a listener actively votes**. No listener → dispatch returns `null` → falls through **unchanged**, so every schema without a custom-scope listener behaves identically. Flagged for security review in the PR.

🔑 **Diagnostic that nailed it:** the test asserting "2 events MUST fire" failing with **"actual size 0"** = the dispatch is never reached, i.e. an earlier branch returns. When an auth/telemetry event count is zero, look for a short-circuit UPSTREAM of the dispatch, not a bug in the dispatch itself.

Related: OR `find()` bare-UUID N+1 in the readOnly guard [[or-magic-table-scan-n1]] (or#2022); RelationHandler `\OC::$server->get()` service-location broke unit tests (or#2024) — inject, don't service-locate.
