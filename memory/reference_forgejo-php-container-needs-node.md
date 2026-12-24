---
name: forgejo-php-container-needs-node
description: Forgejo PHP CI jobs in php:8.3-cli container fail exit-127 because actions/checkout needs node
metadata:
  node_type: memory
  type: reference
  originSessionId: f6c08aba-cbdb-486c-b815-037f7f4ab357
  hub: hub_gates-workflow-wiring
  visibility: public
---

Fleet-wide Forgejo CI gotcha (found 2026-07-05 on softwarecatalog PR #68). The per-app `.forgejo/workflows/tests.yml` PHP jobs (`phpunit-unit`, `phpunit-coverage-ratchet`) and `pre-merge-check-strict.yaml` (`quality-gates`) run inside `container: image: php:8.3-cli` and call `uses: https://github.com/actions/checkout@v4` — a **Node.js action**. Stock `php:8.3-cli` ships **no node**, so checkout dies with `crun: executable file 'node' not found ... exitcode '127'` **before any test runs** (step shows `0s`). Node-container jobs (l10n, vitest) are unaffected.

Regression origin: commit swapping the node-bearing custom `ci-php:8.3` image for stock `php:8.3-cli` (softwarecatalog `e65bf05`). **Fix:** install node in the "Install base tooling" run-step *before* the checkout step:
```
curl -fsSL https://deb.nodesource.com/setup_20.x | bash -
apt-get install -y --no-install-recommends nodejs
```
Symptom vs cause: the failing check looks like a code failure but the code is fine — verify by running `vendor/bin/phpunit --configuration phpunit-unit.xml` in a clean `php:8.3-cli` docker with fresh `composer install` (passes). **Every app has its own copy of tests.yml → this fix must roll out fleet-wide.** softwarecatalog is fixed (PR #68 merged); the rest still red for this reason. See [[ci-phpunit-env-vs-deployed-container]] and [[openbuild-ci-gates-and-phpunit-83]].

Codeberg CI log API returns 404; get logs from the web UI (`/{owner}/{repo}/actions/runs/{run}/jobs/{job}`) — ask the user to paste them. Forgejo runs `pull_request` workflows from the PR **head** (fix in-branch takes effect immediately) on a synthetic merge-ref SHA (not your commit SHA) — map runs to commits via the tasks API `head_sha`.

l10n parity gate (`tests/l10n/check-l10n.js` → `check-l10n-parity.js`): every one of ~36 required locales must have every en.js/en.json key, non-empty. Convention = English-fallback (value===key) for untranslated. No propagation tool exists; fill via script then validate with the parity check. en source uses value===key.
