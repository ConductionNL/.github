---
name: a-fragment-keyed-on-the-title-overlays-nothing
description: "A register.d fragment naming a schema the monolith does not declare creates one instead of failing, so the overlay applies perfectly to nothing"
metadata:
  node_type: memory
  type: reference
  originSessionId: 5590796c-35dc-42c0-b6bc-28ed3af4e28f
  modified: 2026-09-05T09:44:26.843Z
  hub: hub_patterns-openregister-and-ui
  visibility: public
---

`register.d/*.json` fragments overlay `components.schemas` **by key**, and the
merge unions. A fragment naming a key the monolith does not declare therefore
does not fail — it **creates a schema nobody reads**, and the overlay applies
perfectly, to nothing. No error, no warning, no failing test.

## It shipped a security hole for eight months

stackiq's `register.d/catalog-ratings.json` installs the status-gated public
read that REQ-CR-001 requires:

```json
"read": [{"group": "public", "match": {"status": "approved"}}, ...]
```

keyed `assessment`. The slug is `software-review` — `assessment` was the
schema's **title**, and `RenameDutchSchemaSlugs` had moved `beoordeeling` →
`software-review` while the fragment stayed on the title.

So `software-review` kept its base `read: ["public"]`. **Every pending and
rejected review was readable by an unauthenticated caller** — the exact hole the
change was written to close. Fixed 2026-09-04 (stackiq#946).

## Why the tests did not catch it

`DeepMergeAuthorizationTest` proved `deepMergeConfig()` replaces an
`authorization` list rather than concatenating it, and kept proving it. It
builds **its own base**, keyed to match the fragment — so the one thing it
structurally cannot notice is the fragment naming a schema the base lacks.

## The two assertions that do catch it

1. **Every fragment overlays a schema the register declares.** Generic, so the
   next fragment keyed on a title fails immediately.
2. **Assert on the MERGED register**, resolved from the service's own constant
   rather than a literal, **with a control that the BASE is not already
   correct**. Without that control the test cannot tell "the overlay applied"
   from "the base was fine", and keeps passing if the fragment stops merging.

Both are now in stackiq (`ReviewModerationOverlayReachesTheSchemaTest`) and
decidiq (`DecisionCarriesBrcFieldsTest`).

🔑 Fragment content is folded into the import version signature
(`computeConfigVersion()` hashes each fragment), so a fragment edit re-imports
without a manual `info.version` bump.

See [[counting-schema-collisions-was-wrong-three-times]].
