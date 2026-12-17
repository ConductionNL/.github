---
name: quality-workflow-patterns
description: Common CI fix patterns across Conduction apps — PHPCS warnings, ESLint flat config, npm peer deps, license overrides
metadata:
  type: feedback
  node_type: memory
  hub: hub_patterns-ci-gates-and-tooling
  visibility: public
---

When fixing CI quality workflows across Conduction apps, these patterns recur:

**PHPCS warnings-as-errors:** The reusable CI workflow (`ConductionNL/.github`) runs PHPCS under `bash -e`. Exit code 1 (warnings only) causes early exit. Fix: add `--warning-severity=0` to the composer `phpcs` script.

**ESLint flat config:** Apps using `eslint.config.js` (flat config) with ESLint 8 need `@eslint/config-helpers`, `@eslint/eslintrc`, `@eslint/js` in devDependencies. Pin `@nextcloud/eslint-config` to `8.4.1` (not `^8.4.2`) to avoid `eslint-import-resolver-typescript` peer dep conflicts.

**npm peer dep conflicts:** If `npm ci` fails with ERESOLVE, add `.npmrc` with `legacy-peer-deps=true`. Common conflict: `@vue/eslint-config-typescript@13` needs `@typescript-eslint/utils@7.x` but newer resolvers need `8.x`.

**License overrides:** `@fortawesome/free-solid-svg-icons` uses compound SPDX `(CC-BY-4.0 AND MIT)` — add to `.license-overrides.json`. `apexcharts` has a non-standard SPDX field — override or remove (provided by `@conduction/nextcloud-vue`).

**vue-apexcharts:** Provided by `@conduction/nextcloud-vue` — remove from individual app `package.json` dependencies. `@fortawesome` is NOT in nextcloud-vue, apps still need it directly.

**PHPUnit in CI:** Tests run in a real Nextcloud instance. Common failures: missing `tests/bootstrap.php`, case-sensitive directory names (`tests/unit` vs `tests/Unit`), outdated test constructors after refactors.

**Why:** These patterns were discovered fixing all 11 apps in one session. Knowing them saves hours of debugging.
**How to apply:** When a quality workflow fails, check these patterns first before deep-diving.
