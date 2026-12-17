---
name: this-repo-has-two-playwright-configs-and-ci-reads-the-other-one
description: decidiq ships both playwright.config.ts and tests/e2e/playwright.config.ts; raising globalTimeout in the root one did nothing because CI resolves the test-path one first
metadata:
  type: reference
  node_type: memory
  hub: hub_ci-local-verdicts
  visibility: public
---

decidiq ships **two** Playwright configs, and they are both deliberate:

| file | who reads it |
|---|---|
| `playwright.config.ts` (root) | `npm run test:e2e` locally, all three projects |
| `tests/e2e/playwright.config.ts` | **CI** |

The shared `quality.yml` resolves `${playwright-test-path}/playwright.config.ts`
**first** and only falls back to the repo root. `code-quality.yml` sets
`playwright-test-path: tests/e2e`, and its own comment says the repo ships that
file "precisely so lookup (2) hits it".

🔴 **I raised `globalTimeout` to 41 in the ROOT config (#1199) and the next CI
run still stopped at 2280s** — 38 minutes — because CI never read the file I
edited. Running `npx playwright test` from the repo root picks up the root
config, so every local check agreed with me and none of them was the thing under
test.

🔑 **The tell is the number in the failure, not the number in the file you
edited.** "Timed out waiting 2280s" is 38 minutes; the file said 41. When a
config change appears to have no effect, print the value CI actually loaded
rather than the one you wrote.

This is not a duplicate to delete — it is two files that must be told apart. A
budget change belongs in **both**, and the CI-facing one is the one that
decides.

Same family as [[ci-resolves-hydra-gates-at-main-not-the-vendored-tag]]: the artefact CI resolves is not always the one
in front of you.
