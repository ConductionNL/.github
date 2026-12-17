---
name: ci-runs-npm-test-before-test-unit-so-jest-hides-vitest
description: "The shared quality.yml runs `npm run test` before `test:unit`; stackiq's `test` was jest, so CI ran 11 co-located jest specs and never its 119 vitest specs, and their 959 statements counted as uncovered source"
metadata:
  type: reference
  node_type: memory
  hub: hub_quality-coverage-and-tests
  visibility: public
---

Found 2026-11-12 (lane CGC) on stackiq. ConductionNL/.github quality.yml picks the JS test script as `test`, falling back to `test:unit` only when `test` is missing or a placeholder. stackiq had `"test": "jest --silent"` and `"test:unit": "vitest run"`, so CI ran only the 11 jest specs co-located under `src/**/*.spec.js`, never the 119 vitest specs under tests/vitest. Vitest in turn never ran the jest specs, yet `--coverage.include=src/**` counted those spec files as 959 uncovered source statements, which pulled published JS coverage from 45.4% down to 41%.

A port is mechanical: `git mv` each spec to tests/vitest, rename `jest.` to `vi.` (including `jest` split across a line break before `.fn()`), give every `vi.mock` factory a `default` export, swap `require('vue')` in factories for `await import('vue')`, and mock router and l10n where the spec relied on the real packages. Script: `~/sig-lanes/cgc/tools/port_jest.py REPO [--write]`.

Also: Vitest writes no coverage summary when any test fails unless `--coverage.reportOnFailure=true` is passed.

**How to apply:** for any app, check `grep '"test"' package.json` against which suite holds the tests, and `git ls-files 'src/**/*.spec.js'` before trusting a JS coverage figure.

Related: [[risky-tests-contribute-zero-coverage]]
