---
name: a-ci-only-appconfig-read-returned-empty
description: On versioniq CI, a write made in the Playwright page is not visible to a read made through page.request; four e2e specs turned on it
metadata:
  type: reference
  node_type: memory
  hub: hub_tests-e2e-playwright
  visibility: public
---

Resolved as a TEST-SIDE rule 2026-09-08; the underlying CI behaviour is still unexplained.

**The rule.** Across the four specs in versioniq's auto-update block the outcome
depends only on which context does the writing:

| writes with | reads with | result |
|---|---|---|
| `page.request` | `page.request` | passes |
| the page | the page | passes |
| the page | `page.request` | FAILS |

Measured, not inferred: the app's own PUT returned `autoUpdateEnabled: true`
while a `page.request` read polled 20s twice and saw `false`; earlier the same
read through the provisioning API returned `""` twenty-one times over 19s.

**How to apply.** In a Playwright spec, verify a write in the context that made
it. A page write is verified by reloading and reading the UI back, which still
re-fetches from the server and so still fails if nothing was persisted. Do NOT
verify a page write through `page.request`, and do not verify anything through
the provisioning API: it answers an unset key and a key it cannot see with the
same empty string, so it cannot tell "never saved" from "cannot see".

**A second red spec was collateral.** The kill-switch spec restores state at the
END of its body, which is skipped on failure, and the next spec asserted a hint
that only renders while the switch is off. Cleanup that must survive a failure
belongs in `afterEach`. See [[fix-the-locator-not-the-spec-that-failed]] — the spec CI names is often the
victim.

**Eliminated with evidence** (do not re-tread): app id matches; no
password-confirmation dialog in the failing snapshot; the provisioning API reads
bool-typed keys fine on a live NC 34; no config lexicon; `setTypedValue()` DOES
clear the APCu snapshot (`AppConfig.php:912`); `PolicyStore` writes a string just
as `PinStore` does and the pin specs pass; the app code is BYTE-IDENTICAL to a dev
instance where the whole sequence works; and CI runs `php -S` single-process with
no `PHP_CLI_SERVER_WORKERS`, so a parallel-request cache race is not available
either. CI sets `memcache.distributed` to APCu as well as `.local`; the dev
instance sets only `.local`. That difference is untested.

Result: 92 passed / 4 failed / 6 flaky -> 101 passed / 1 failed / 0 flaky, then
the last one. See [[consolidating-migrations-and-renaming-tables]].
