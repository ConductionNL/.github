---
name: the-obvious-fix-for-one-gate-breaks-a-passing-one
description: "Two CI gates can be in tension, so a checker's own suggested remedy swaps one red gate for another"
metadata:
  node_type: memory
  type: reference
  originSessionId: 52d46130-550c-43fa-b074-2e9b98b8d718
  modified: 2026-08-21T07:35:35.078Z
  hub: hub_ci-local-verdicts
  visibility: public
---

**BEFORE APPLYING THE FIX A CHECKER SUGGESTS, CHECK WHAT IT DOES TO THE OTHER GATES.**

openregister #2634, 2026-08-21. `Frontend Check (test:l10n)` red:

```
l10n-check: FAIL — 17 translation key(s) used in source but MISSING from l10n/en.js
Add the missing source strings to l10n/en.js, or run
  node tests/l10n/check-l10n.js --write
to extract them automatically.
```

Ran `--write`. `test:l10n` went green — and `test:l10n:parity`, which had been PASSING, went red across all 36 locales, because the 17 strings now existed in `en.js` and nowhere else. **Both gates are in the same `frontend-checks` list.** The checker's own advice cannot be followed in isolation; it only completes if you also translate 17 strings × 36 locales.

🔑 **BASELINE EVERY GATE BEFORE AND AFTER, NOT JUST THE ONE YOU ARE FIXING.** The measurement that settles it is cheap: stash the change, re-run, compare.

```
baseline: eslint FAIL(5)  test:l10n FAIL(17)  parity PASS
--write:  eslint FAIL(5)  test:l10n PASS      parity FAIL(36 locales)   <- worse
shipped:  eslint PASS(0)  test:l10n FAIL(17)  parity PASS               <- one gate fixed, none broken
```

**Never trade a passing gate for a failing one to make a different one green.** Leaving `test:l10n` at exactly 17 — verified by stashing and re-running, not assumed — is the honest outcome.

**A key rename is not translation work.** The 3 remaining eslint errors were `@nextcloud/l10n-enforce-ellipsis` (`'Saving...'` → `'Saving…'`), which changes the translation KEY and would have added 2 more missing keys everywhere. But all 37 catalogues already held `"Saving..."` with real human values, so each locale's own value was read out and written back under the new key with only the glyph normalised (`"Opslaan…"`, `"Wird gespeichert…"`, `"Сохранение…"`). Nothing invented. Applied through the repo's own gated writer (`scripts/l10n/apply.js`, six refusal gates), 36 applied / 0 refused.

⚠️ **`eslint --fix` MADE IT WORSE.** It rewrote a large set of unrelated files and INTRODUCED errors (`defineOptions() cannot be used to declare props`, a batch of `no-use-before-define`). Reverted `src/` wholesale and did the five by hand. On this codebase the error count goes UP.

⚠️ **Do not fabricate values to close a translation gate.** This programme runs a `--strict-identical` audit precisely to catch placeholder-shaped filler, and has a 2284-line runbook plus per-locale register verdicts. 612 machine-translated strings would pass the count and fail the point.

Related: [[coverage-guard-fails-on-measurement-noise]], [[a-coverage-drop-can-be-the-ruler-not-the-tests]]
