---
name: or-per-object-authorization-leaks-on-list
description: "OpenRegister per-object `_authorization` action overrides are honoured on find and IGNORED by both list emitters — denied object is returned by list"
metadata:
  node_type: memory
  type: reference
  originSessionId: c4ba9dbc-9433-4db6-8844-a3bd295e72c7
  modified: 2026-08-02T10:10:07.409Z
  hub: or-gotchas
  visibility: public
---

**Live access-control leak in OpenRegister, confirmed 2026-08-02 on the dev
instance.** An object whose `_authorization` column narrows its own action (e.g.
`{"read": ["admin"]}` — a feature live since "Wave-12 Fix 5") is:

- **DENIED** by `PermissionHandler::hasPermission()` — `resolveAuthorization()`
  layers the per-object block over the schema's, action by action;
- **RETURNED** by the QueryBuilder list emitter, by the raw-SQL UNION emitter, and
  by `MagicRbacHandler::hasPermission()`.

Cause: `MagicRbacHandler::resolveSchemaAuthorization()` calls
`resolveAuthorization($schema)` with **no object**, so the per-object layer never
applies; and `hasPermission()` reads `$schema->getAuthorization()` directly, which
skips even the register cascade.

🔑 So "seal this one record by overriding `update`/`delete` to `["admin"]`" — which
the resolver's own docblock advertises — protects the single-object path and leaves
the record listed to everyone.

Pinned by `tests/Db/PrivateScopeParityIntegrationTest::testPerObjectActionOverrideIsNotYetHonouredByTheListPaths`
on branch `docs/shared-credentials-and-flows-spec`. The test asserts the DIVERGENCE,
so it fails when someone fixes it — that is the intended signal. Tracked as task
3.8 of `openspec/changes/object-level-sharing-and-private-scope`.

NOT fixed by the `private` scope work: that added a `scope` key to the same column
and honoured **that key** on all four paths. Making the per-object ACTION rules
row-level in SQL is separate and harder — the list emitters would have to evaluate
each row's JSON rule list.

🔑 The `scope` key IS safe on all four paths because it is a single enum compared by
one shared SQL predicate (`ObjectScopeResolver::notPrivateSql()`), not a rule list.

Related: [[magicmapper-rbac-arg-bug]],
[[publish-is-rbac-not-self-published]],
[[parity-test-compared-one-implementation-with-itself]].
