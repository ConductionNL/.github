---
name: hydra-gates-vendored-contract-shadows-the-real-one
description: "conduction/hydra-gates claims the OCA\\OpenRegister\\Contract\\ namespace in its composer autoload, so a vendored copy in ANY of 9 apps shadows openregister's real contract at runtime — patchObject() is missing from the surface consumers bind to"
metadata:
  node_type: memory
  type: reference
  originSessionId: 50a863ee-db9c-4b52-9004-08648059a923
  modified: 2026-08-19T22:51:54.200Z
  hub: hub_platform
  visibility: public
---

🔴🔥 **A GATE PACKAGE CLAIMS THE APP'S OWN CONTRACT NAMESPACE, SO ANOTHER APP'S
VENDOR DIRECTORY DECIDES WHAT `ObjectServiceInterface` MEANS.**

2026-08-19/20, found by running openregister's unit suite **inside the booted
Nextcloud container** (it cannot run on the host — see below).

`vendor/conduction/hydra-gates/composer.json` declares:

```json
"autoload": { "psr-4": { "OCA\\OpenRegister\\Contract\\": "hydra-gates/contracts/" } }
```

That prefix is **longer** than openregister's own `OCA\OpenRegister\` → `lib/`,
so PSR-4 longest-prefix-wins hands the class to the gate package. openregister's
own `autoload_classmap.php` even points at it explicitly:

```
'OCA\OpenRegister\Contract\ObjectServiceInterface' => $vendorDir . '/conduction/hydra-gates/hydra-gates/contracts/ObjectServiceInterface.php'
```

🔑 **Nine repos vendor it** — decidesk, hermiq, larpingapp, nldesign,
openconnector, openregister, portaliq, scholiq, softwarecatalog — so under
`OC_App::loadApps()` the **winner is whichever app registers first**. Measured:

```
WINNER: /var/www/html/custom_apps/softwarecatalog/vendor/conduction/hydra-gates/
        hydra-gates/contracts/ObjectServiceInterface.php
hasPatchObject: NO
```

**softwarecatalog's** copy defined openregister's contract. Fixing openregister's
own vendored copy changed nothing — another app still won.

## Why it matters (not cosmetic)

The vendored copy differs from `openregister/lib/Contract/ObjectServiceInterface.php`
in **method surface**, not just prose:

- it is **missing `patchObject()`** — the read-merge-write path — so the safe
  merging write is *unreachable through the contract consumers type-hint*;
- its `updateObject()` summary reads **"Apply a partial update to an existing
  object."** while the method **REPLACES**. openregister's own contract carries a
  paragraph explaining that this exact wording "sent a consumer down the erasing
  path" and silently erased every field not sent.

`openregister/tests/Unit/Service/ObjectServiceUpdateVersusPatchTest` catches all
three (1 error + 2 failures). **These are true positives — do not "fix the test".**

## The fix: it is a RELEASE gap, not a code gap → [.github#514](https://github.com/ConductionNL/.github/issues/514)

⚠️ **Correction to my first reading.** I checked the local `.github` checkout,
found 0 `patchObject`, and concluded upstream was broken. That checkout sat on
another agent's branch. Upstream `main` is **already fixed**:

| | `patchObject` | stale summary |
|---|---|---|
| **v1.8.0** — latest tag, in every `composer.lock` | ❌ 0 | ⚠️ 1 |
| **main** | ✅ 1 | ✅ 0 |

`f8cad2f0` *"ship patchObject() so the published contract has one definition"*
(08-17) landed **after** v1.8.0 was cut (`9fc64ab9`, 08-15). So the fix exists and
is simply **unreleased** — cutting v1.8.1 propagates it.

🔑 **Check the TAG the lockfile pins, not the branch you have checked out** — and
never read a shared checkout's branch as upstream truth.

⚠️ Cutting that tag is not a one-file release: **56 commits** are unreleased on
main, including gate-behaviour changes (phpcs errors now fail the gate #483,
gate-8 null-consumption #506, coverage-guard deletions #480). The gate *scripts*
already run from `.github@main` so their behaviour is live regardless; the tag
mainly propagates `contracts/` and `quality-config/`.

The deeper fix is that hydra-gates should not claim a runtime PSR-4 prefix for
another app's namespace — ship the contract for static analysis only.

## Related: openregister's unit suite cannot run on the host

`tests/bootstrap.php` boots NC when a server tree is present; the host checkout is
**"Not installed"** (the installed instance lives in Docker), so it half-boots and
exhausts memory in `ServerContainer.php` — at 128 MB **and** at 2 GB. The
documented `OPENREGISTER_TEST_SKIP_NC=1` escape hatch did **not** change the
outcome. Run it in the container instead:

```
docker exec -w /var/www/html/custom_apps/<app> nextcloud php -d memory_limit=3G vendor/bin/phpunit --no-coverage
```

There it runs: **16 839 tests, 37 875 assertions**, leaving exactly the 3 real
failures above. See [[a-stub-never-fires-when-the-real-class-is-cloned]]
and [[stub-must-mirror-the-real-class-method-surface]].

## Rolling the fix: ADDING a method to a published interface is a fleet-wide break

2026-08-20. Cut **v1.8.1** from main (63 unreleased commits) and rolled all 17
apps' `composer.lock`. Verified end-to-end: openregister's 3 red tests went
`OK (6 tests, 30 assertions)` — but only AFTER **softwarecatalog's** vendor was
updated too, because its copy was still the runtime winner. Updating openregister
alone changed nothing, measured twice.

🔴 **`patchObject()` arriving on the contract fatals every implementer that lacks
it**: `Class ... contains 1 abstract method and must therefore be declared
abstract`. A load-time fatal — the suite dies before one test runs. Hit pipelinq
(`tests/Stubs/Service/ObjectService.php`) and shillinq (`InMemoryObjectServiceStub`,
`DuckObjectServiceAdapter`). 🔑 **Before publishing a new interface method, grep
the fleet for `implements <Interface>`** — mocks are fine, concrete stubs are not.

🔴🔥 **I pushed the stub fix to the SAME PR branch and the PR merged without it**,
so pipelinq's `development` sat broken until a follow-up PR. **A dependent fix
must land in the SAME commit as the change that needs it, or before it — never as
a later push to a branch that may already be merging.**

⚠️ Gate behaviour rides along with a contract release: decidesk's `gate-7` went
success → **FAIL, 15 NoAdminRequired methods without guards**, purely because the
gate stopped under-reporting (see decidesk#484). Not a regression — establish
parity by the LOCK-CHANGE TIMESTAMP before blaming a bump.
