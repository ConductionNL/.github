---
name: or-application-schema-drops-unknown-write-fields
description: "OpenRegister SILENTLY DROPS properties the schema does not declare — openbuild's rollback wrote manifest+version to two non-existent fields and restored nothing for months"
metadata:
  node_type: memory
  type: reference
  originSessionId: 62006e25-8bbc-4e3a-89d5-a641e6a874e7
  modified: 2026-08-02T16:45:40.788Z
  hub: or-gotchas
  visibility: public
---

`ApplicationVersionsTab.onRollback` did:

```js
obPatchApp({ manifest, version: `${v}-rollback-${hex}`, status: 'draft' })
```

`obPatchApp` PUTs the whole object at `/api/objects/openbuild/application/{uuid}`.
The `application` schema declares **15 properties and NEITHER `manifest` NOR
`version` is one of them** — OR dropped both, only `status` survived. Since a
rolled-back app is normally *already* a draft, **rollback was a visible no-op**.
Fixed in openbuild#94 by PUTting `/apps/openbuild/api/applications/{slug}/manifest`
(the route `ApplicationManifestTab` had ALREADY moved to, with a comment saying
why — the versions tab was never updated).

🔑🔥 **A write to a non-schema property is silently discarded.** Before trusting any
PUT, check the field is in `GET /api/schemas/{id}` → `properties`. Same failure
class as [[parity-test-compared-one-implementation-with-itself]]: the
code names a field, so the field looks real.

🔑🔥 **Positive control MUST change a KNOWN property to a NEW value.** My first
control asserted `status === 'draft'` after the write — but it was already
'draft', so it proved nothing. The valid one:

```
PUT description: 'CONTROL_MARKER_XYZ789'   -> persisted   (PUT landed)
    version:     'PROBE-rollback-deadbeef' -> None        (DROPPED)
    manifest:    {probeMarker: ...}        -> None        (DROPPED)
```

⚠️ Two ways my own e2e test was incapable of catching this, both found only
because I ran the negative control:
- Every seeded snapshot carries the SAME empty manifest, so "restored" and "did
  nothing" were byte-identical → **plant a distinct state FIRST**, assert it's gone.
- I resolved the rollback target as "first non-production row in the API
  response" — a DIFFERENT row than the first Roll back button on screen — so the
  spec **failed against a working fix**. Read the identifier from the DOM row that
  owns the control you click.

⚠️ `GET /applications/{slug}/manifest` returns an **EFFECTIVE** manifest (`runtime`
injected, `name` added server-side); PUT expects `{ manifest }`. A whole-document
comparison against a stored snapshot can never match — compare `menu`/`pages`.

⚠️ A destructive spec needs its OWN fixture app: this one mutates the active
manifest twice per run and `versionRouting.spec.ts` reads `/manifest?_version=`
off `pw-verchain`.

Related: [[setup-wizard-modal-blocks-every-e2e-test]] ·
[[or-saveobject-put-semantic-nulls-omitted]]
