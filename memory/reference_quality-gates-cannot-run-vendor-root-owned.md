---
name: quality-gates-cannot-run-vendor-root-owned
description: "In hrmq (and likely siblings) composer phpcs/phpstan cannot run at all — their config lives in vendor/conduction/hydra-gates, which is locked but NOT installed, and vendor/ is root-owned so composer install fails"
metadata:
  node_type: memory
  type: reference
  originSessionId: 99ca41fe-61e1-4d33-8949-fc5289b47e34
  modified: 2026-08-19T10:35:27.363Z
  hub: dev-environment
  visibility: public
---

`composer phpcs` and `composer phpstan` in **hrmq** both fail before analysing anything:

```
ERROR: Referenced sniff "vendor/conduction/hydra-gates/quality-config/phpcs.xml" does not exist.
File '.../vendor/conduction/hydra-gates/quality-config/phpstan-base.neon' is missing or is not readable.
```

`conduction/hydra-gates` **is** in `composer.json` (`^1.0`) and **is** in `composer.lock`. It is
simply not installed. And `composer install` cannot fix it:

```
vendor/ and vendor/composer/ are owned by root:root
copy(.../vendor/composer/tmp-*.zip): Failed to open stream: Permission denied
```

Same root cause as the `.phpunit.cache` permission warning phpunit prints on every run.

**Why this matters more than it looks:** these two tools do not report "I could not run" in a way a
skim distinguishes from "no findings". A `composer check:strict` loop over
`lint phpcs phpmd psalm phpstan test:all` reports SOME CHECKS FAILED, and the natural reading is
that the code failed a check — not that two of the six never analysed a file. **Two of the fleet's
six PHP gates are dark in this checkout.**

**Workaround that actually measures something** — a sibling app has the package vendored
(`docudesk`, `hermiq`, `launchpad`, `nldesign`, `nextcloud-app-template` all do). Do NOT point
phpcs at the sibling ruleset directly: hrmq's own `phpcs.xml` scans `lib` only and **excludes**
`CustomSniffs.Functions.NamedParameters.RequireNamedParameters` (1,418 findings of tracked debt),
`Squiz.PHP.DisallowInlineIf`, `Generic.Files.LineLength.MaxExceeded` and four more. Running the
sibling ruleset raw reports hundreds of violations hrmq has deliberately excluded.

Instead rewrite hrmq's own ruleset's `<rule ref>` to the sibling path, **inside the repo** (phpcs
resolves `<file>lib</file>` and the custom-sniff paths relative to the ruleset's location, so a
`/tmp` copy errors with "coding standard is not installed"):

```bash
CFG=$(cd ../hermiq/vendor/conduction/hydra-gates/quality-config && pwd)
sed "s#vendor/conduction/hydra-gates/quality-config/phpcs.xml#$CFG/phpcs.xml#" phpcs.xml > phpcs.local-tmp.xml
./vendor/bin/phpcs --standard=phpcs.local-tmp.xml lib/Service/YourFile.php
rm -f phpcs.local-tmp.xml
```

Label the result honestly: a **sibling copy** of a package that comes from `.github@main`, so it may
be stale — see [[an-expression-of-a-pattern-matches-the-pattern]] on vendored gate copies.

`psalm` and `phpunit` are unaffected and DO run.

**Sibling finding, same disease, JS side:** hrmq's `node_modules` holds
`@conduction/nextcloud-vue 1.0.0-beta.215` while `package-lock.json` pins `2.2.0-vue3.2`, and
`node tests/validate-widget-keys.js` FAILS at clean HEAD because of it. Baseline any validator
against a clean `git stash --include-untracked` before attributing its failure to your change —
see [[stale-node-modules-green-build-broken-app]].

**How to apply:** before claiming a PHP change is gate-clean in hrmq, check that
`vendor/conduction/hydra-gates` exists. If it does not, say which gates ran and which could not,
rather than reporting the composer script's aggregate verdict.
