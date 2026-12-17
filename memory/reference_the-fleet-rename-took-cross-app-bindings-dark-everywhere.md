---
name: the-fleet-rename-took-cross-app-bindings-dark-everywhere
description: "The iq rename moved BOTH the app id and the PHP namespace, and every consumer binding pinned to one spelling failed closed and silently across five apps"
metadata:
  node_type: memory
  type: reference
  originSessionId: d9930cc3-dce7-4ad2-8651-b1c5a0731b79
  modified: 2026-09-06T18:51:32.199Z
  hub: hub_blast-radius
  visibility: public
---

The 2026-08 iq rename moved **two** identities per app: the `<id>` in
`appinfo/info.xml` AND the PSR-4 root. Measured 2026-09-06: `main`, `beta` and
`development` all carry the new name for openconnector→integriq,
docudesk→filinq, nldesign→thematiq, softwarecatalog→stackiq,
larpingapp→larpinq, procest→dossiq, scholiq→learniq, decidesk→decidiq,
openbuild→buildiq, doriath→keepiq. **The rename is released, not in flight** —
the old note in `FleetAppId`'s docblock claiming beta/main still ship the old id
was already wrong.

**Every consumer binding fails CLOSED and SILENTLY.** Thirteen filinq call sites
across five apps were dark for two weeks with every test, gate and lint green:

| shape | stale-name behaviour |
|---|---|
| `registerEventListener($fqcn, …)` | key never matches a dispatched event, listener never fires |
| `class_exists($fqcn)` | `false`, guard returns early |
| `$event instanceof $fqcn` | `false`, handler returns early |
| `$container->get($fqcn)` | throws into a `catch` that degrades gracefully |
| `isInstalled('docudesk')` | `false`, feature reports "app not installed" |

🔑 **The old namespaces cannot be inferred from the id.** `openbuild` shipped
`OCA\OpenBuilt` (a typo), larpingapp had `OCA\DsoNextcloud` before
`OCA\LarpingApp`. Read each from that app's own `composer.json` history:
`git log origin/main --format=%H -S'"OCA\\' -- composer.json`, then `git show
<sha>^:composer.json`.

**The fix**: `lib/Support/FleetAppId.php` — it already resolved the ID half
(pipelinq, learniq, openregister, shillinq had it). Extended 2026-09-06 with the
CLASS half: `NAMESPACES`, `classCandidates()`, `resolveClass()`, `getService()`,
`isInstanceOf()`. Fixing one half and not the other leaves the integration just
as dark. Register listeners under **every** candidate name — dispatch matches
the concrete class, so names that never materialise are inert.

⚠️ `getService()` returns null; `$container->get()` threw. Callers whose
`*Available()` probe wraps the resolve in try/catch read a **throw** as absence
and a **null** as success — those accessors must keep throwing.

**The instrument that was missing**: `FleetAppIdTest::testNoStaleCrossAppNamespaceIsBoundDirectly`
scans `lib/` and fails when a retired namespace is bound *alone*. A file naming
both spellings is binding defensively and passes. Prove it with a negative
control — reintroduce one stale binding, confirm the failure names file+line.

⚠️ `phpcs.xml` scopes to `<file>lib</file>` in these apps, so `tests/` is
**never linted by CI** (larpinq's renderer test carries 138 invisible errors).
Run `./vendor/bin/phpcs --standard=phpcs.xml` with no paths to see what CI sees.

⚠️ A clone placed under `server/apps-extra/` makes decidiq's and dossiq's
phpunit bootstrap load the real `../../../lib/base.php` → "Cannot declare class
OC". Clone to `~/fleet-fix/` instead.

Merged 2026-09-06: shillinq#1525, larpinq#696, humaniq#356, decidiq#1222,
dossiq#1863. See [[filinq-review-2026-09-06]].
