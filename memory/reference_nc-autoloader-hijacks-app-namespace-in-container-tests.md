---
name: nc-autoloader-hijacks-app-namespace-in-container-tests
description: "Once lib/base.php loads, NC's app autoloader resolves OCA\\<App>\\* to the INSTALLED app — so a unit suite run in the dev container tests the DEPLOYED code, not your working copy. CI is immune only because it deploys the code under test first."
metadata:
  node_type: memory
  type: reference
  originSessionId: 0cbd7478-2474-48c0-9420-2f7069574481
  modified: 2026-08-06T07:24:35.887Z
  hub: hub_gates-tests-e2e-and-coverage
  visibility: public
---

Hit 2026-08-05/06 adding a connectivity check to openregister's flow engine, trying
to run the unit suite locally against the change.

## The trap

openregister's CI recipe is documented in `api-test-coverage.yml` and reads:

> Copy the app OUT of /var/www/html first: when phpunit runs from inside
> custom_apps, NC's autoloader (already loaded by base.php) hijacks the bootstrap.

Copying out is necessary but **NOT sufficient**. Measured with reflection, from a
copy at `/tmp/ortest` with its own `vendor/`:

```php
require "/tmp/ortest/vendor/autoload.php";
require "/var/www/html/lib/base.php";
(new ReflectionClass("OCA\\OpenRegister\\Service\\Flow\\FlowNodeRegistry"))->getFileName();
// => /var/www/html/custom_apps/openregister/lib/Service/Flow/FlowNodeRegistry.php
```

Composer's autoloader wins **until** `base.php` registers Nextcloud's app
autoloader; after that the app namespace resolves to the INSTALLED app. Without
base.php the class resolves to the copy — which is why the check must be done
WITH base.php loaded, exactly as phpunit will.

## 🔑🔥 Why CI never notices, and why that makes it dangerous

CI **deploys the PR's code first**, so the installed copy and the copy under test
are byte-identical and the hijack is invisible. Run the same documented recipe
locally against an older deployment and the suite reports on the DEPLOYED app: a
green that says nothing about your change, produced by the project's own
instructions.

The tell was `MethodCannotBeConfiguredException: Trying to configure method
"isTerminal" which ... does not exist` — for a method that plainly existed in the
file I had just written.

## What to do

- **Positive control first.** Before trusting any local run, reflect the class and
  assert the resolved path is your copy, with `base.php` loaded.
- Bare `php:8.4-cli` cannot substitute: `nextcloud/ocp` ships **no autoload
  block**, so OCP classes are never autoloadable from vendor. The repo's
  `tests/stubs/*` cover only a few; `FlowNodePreflightTest` errors 15/15 there.
  CI's own comment says the unit suite "CANNOT run in a bare PHP CI container".
- Practical consequence: for a change to an installed app, **CI is the
  authoritative gate**. Say so in the PR rather than implying a local green.

Related: [[hermiq-phpunit-via-nextcloud-container]] (run `composer
install` IN the worktree — a mounted `vendor/` tests the main checkout's `lib/`),
same failure class one layer down.
