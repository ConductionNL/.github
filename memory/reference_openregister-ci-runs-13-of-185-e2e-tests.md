---
name: openregister-ci-runs-13-of-185-e2e-tests
description: "openregister's CI Playwright job runs tests/e2e/ci (13 tests), not the 185-test project; a green Code Quality run is not evidence any e2e ran"
metadata:
  node_type: memory
  type: reference
  originSessionId: 95367076-de5f-4bc9-bc7a-2bd5c2b85bb7
  modified: 2026-08-29T21:18:06.604Z
  hub: hub_patterns-tests-and-e2e
  visibility: public
---

**openregister ships 185 chromium e2e tests and CI enforces 13 of them.**
`code-quality.yml` sets `enable-playwright: true` but `playwright-test-path:
tests/e2e/ci`. That is deliberate, and the config says why: running the whole of
`tests/e2e` "is how this repo ended up with an E2E job that had never
succeeded. The floor is green and it grows."

So the full project is a SUPERSET the repo has not adopted. Measured 2026-08-29
against the local dev instance:

| scope | result |
|---|---|
| `tests/e2e/ci` (what CI enforces) | **13 passed**, 4.2 min |
| full chromium project | 128 passed, **22 failed**, 22 skipped, 13 never ran |

The full run hits the suite's own 2280s cap, which is why 13 never ran: an
incomplete run, not 185 verdicts. Of the 22 failures, **11 are one file**,
`workflows/dsar-cases.spec.ts`, all the same symptom (`.avgTable,
.empty-content` resolves in the DOM but is `hidden`). Reporting those 22 as a
regression would be [[a-long-red-suite-trains-you-to-dismiss-real-defects]] in
reverse: they are known excluded debt, not new breakage.

⚠️**PHPUnit and Playwright sit behind a changed-paths gate**, so on a docs-only
diff the E2E job is ABSENT from the run entirely, not even listed as skipped. A
green Code Quality run on `development` is therefore not evidence that any e2e
executed. Check the job list, not the colour. See [[hub_ci-lies]].

**Running it locally, in order:**

1. `npx --yes npm@11 ci` — npm 10 fails with a bogus lockfile error naming an
   unrelated package, because `.npmrc` uses `min-release-age` (npm 11+).
2. Seed inside the container:
   `docker exec -u www-data -w /var/www/html nextcloud bash custom_apps/openregister/tests/e2e/ci/seed.sh`
3. 🔑 The seed's LAST step fails when run that way: its `skip-demo-data` POST
   targets `localhost:8080`, which inside the container is nothing. Repeat it
   from the HOST or the first-run wizard overlay blocks every click
   ([[a-first-run-overlay-breaks-every-e2e-that-clicks-behind-it]]):
   `curl -u admin:admin -X POST -H 'OCS-APIRequest: true' --data '{}' http://localhost:8080/index.php/apps/openregister/api/setup/action/skip-demo-data`
4. `PLAYWRIGHT_BASE_URL=http://localhost:8080 npx playwright test tests/e2e/ci --project chromium`
   — there is deliberately NO default base URL; unset must fail rather than
   silently target the shared instance.

Related: [[hub_build-deps-e2e]].
