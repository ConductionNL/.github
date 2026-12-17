---
name: rbac-false-resolver-inherited-by-controllers
description: A resolver that loads with _rbac false for the ENGINE is inherited by every controller that calls it — OR flow retry() was an open IDOR for exactly this reason
metadata:
  node_type: memory
  type: reference
  originSessionId: c4ba9dbc-9433-4db6-8844-a3bd295e72c7
  modified: 2026-08-02T20:51:39.898Z
  hub: hub_gates-defects-behind-green
  visibility: public
---

**OpenRegister `FlowRunController::retry()` took a run UUID and re-ran it with no
ownership check of any kind** (found 2026-08-02, fixed in or#2290). Any
authenticated user could re-run anybody's flow — and therefore whatever that flow
does, with whatever credentials it is wired to. Measured: 28 live flows, 2
owners, every one re-runnable by either. `test()` and the MCP `runFlow` tool had
the same gap.

🔑🔥 **The cause is a shared resolver that is CORRECTLY unauthenticated.**
`OpenRegisterFlowResolver::resolveFlow()` calls
`objectService->find(..., _rbac: false)` on purpose: the engine runs a flow AS ITS
OWNER, and background jobs, triggers and retries have no session to evaluate. But
the request-handling endpoints called the same resolver and silently inherited
the bypass.

**So: whenever a service loads with `_rbac: false`, every CALLER is unauthorised
by default.** Grep for `_rbac: false` and ask, per call site, whether a request
can reach it. The resolver is not the bug and must not be "fixed" — the guard
belongs at the request boundary.

🔑 The guard: resolve the same object through `ObjectService` with RBAC **on**,
and return the SAME "no such thing" answer for denied and missing, so the
endpoint cannot be used to discover which ids exist.

🔑 `run` / `use` are EXTENSION verbs — core's permission bitmask has neither — so
per ADR-010 Rule 4 they are enforced at the endpoint that performs the action,
never by widening the RBAC vocabulary. `ObjectGrantResolver::grantCarriesVerb()`
reads them from `IShare`'s attribute bag and is deliberately separate from
`isGranted()`, which answers only for the five core verbs.

Related: [[or-per-object-authorization-leaks-on-list]],
[[shared-e2e-job-never-succeeded-and-irepairstep-rbac]] (repair steps
run with no session — the same "no session" reasoning, different consequence).
