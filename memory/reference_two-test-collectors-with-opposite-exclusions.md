---
name: two-test-collectors-with-opposite-exclusions
description: "Moving a spec out of one runner's directory moves it into another runner's, because jest and playwright exclude each other's homes by name"
metadata:
  node_type: memory
  type: reference
  originSessionId: c0c5d485-dfc3-4b5e-9df1-7fe144d23bab
  modified: 2026-08-28T18:36:22.859Z
  hub: hub_tests-runs-that-never-ran
  visibility: public
---

Measured 2026-08-28 on openregister#2978. A Playwright spec that needs an
already-booted demo must not be collected by CI. So I put it in
`tests/demo-e2e/` rather than `tests/e2e/`, because `playwright.config.ts` sets
`testDir: './tests/e2e'` and anything there runs in CI.

That broke `Frontend Tests (unit)`. `jest.config.js` ignores
`<rootDir>/tests/e2e/` **by name** — the Playwright suite — so the new
directory was collected by jest instead, which then tried to run a Playwright
spec.

**Why:** each runner's ignore list names the *other* runner's directory
literally. A new directory belongs to neither list, so it is collected by
everything.

**How to apply:** when adding a test directory, name it in EVERY collector's
exclusions, not just the one you were thinking about. Enumerate them first:
`playwright.config.ts` (`testDir`/`testIgnore`), `jest.config.js`
(`testPathIgnorePatterns`), and the prettier/eslint globs. Verify by LISTING
what each collector picks up (`jest --listTests`), not by reading the pattern —
with the ignore jest collected 0 files, without it 1, and that diff is the
proof. Related: [[two-checks-over-one-artefact-can-be-mutually-unsatisfiable]],
[[a-scratch-dir-probe-omits-the-repo-config-that-decides-the-answer]].
