---
name: referencetype-must-be-the-integration-id
description: "A schema property's AD-18 `referenceType` MUST be a registered integration id, not a semantic word. The validator throws on a miss — but nothing calls it, so a wrong value is inert until the day it is wired."
metadata:
  node_type: memory
  type: reference
  originSessionId: cf0490cd-c7d0-4f66-8315-904cf1e22538
  modified: 2026-09-04T05:54:38.342Z
  hub: hub_patterns-openregister-and-ui
  visibility: public
---

🔴 **`referenceType` on a schema property is an INTEGRATION ID, not a loose
word.** `PropertyReferenceTypeValidator::validate()` resolves it through
`IntegrationRegistry::isValidIntegrationId()`, which is
`isset($this->providers[$id])` — a lookup in the provider map keyed by **leaf
id** — and **throws** `InvalidArgumentException` on a miss.

So `referenceType: 'project'` for a leaf whose id is `planninq-projects` is a
schema that fails to import.

## Why nobody has noticed

**Nothing calls the validator.** It is registered as a DI service in
openregister's `Application.php` and its own registration comment says it is
"consumed by schema-property validation paths that opt in to the new
referenceType marker" — and no path has opted in. Grep confirms: zero callers
outside its own file and its sibling validator's docblock.

So a wrong value is **inert today and fatal the day somebody wires it**. That is
the shape of thing that passes every check and then breaks a release.

⚠️ **humaniq carries this**: leaf id `humaniq-hours`, `REFERENCE_TYPE = 'hours'`.
No schema declares that marker yet, so it is latent rather than broken.

## What to write

Make `REFERENCE_TYPE` equal `LEAF_ID`, on both halves, and use that string on
the schema property. It satisfies the validator's real contract AND makes the
render-layer match unambiguous — property and descriptor spell the same string.

🔑 **Write it as a LITERAL, not `self::LEAF_ID`.**
`scripts/check-integration-parity.js` reads the constant with a REGEX over the
source (`/REFERENCE_TYPE\s*=\s*'([^']+)'/`), so a constant expression reads as an
EMPTY value and gate-24 reports the half as *unreadable*. Verified both ways.

Related: [[a-cross-app-leafs-js-half-was-never-loaded]] · [[present-is-not-wired]]
