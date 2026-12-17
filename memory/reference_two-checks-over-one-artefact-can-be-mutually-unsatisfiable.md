---
name: two-checks-over-one-artefact-can-be-mutually-unsatisfiable
description: opencatalogi's check:l10n-js wants en.js to match en.json; check:l10n wants en.js to hold only reachable keys. When en.json carries dead keys, satisfying one breaks the other, and a STALE artefact hides the conflict.
metadata:
  type: reference
  node_type: memory
  hub: hub_tests-assertions-and-mutation-checks
  visibility: public
---

Found 2026-08-27 fixing a red `check:l10n-js` on opencatalogi.

🔴🔥**TWO CHECKS OVER THE SAME GENERATED ARTEFACT CAN BE MUTUALLY
UNSATISFIABLE, AND STALENESS IS WHAT HIDES IT.**

- `check:l10n-js` — `l10n/<locale>.js` must equal what `build-l10n-js.js`
  generates from `l10n/<locale>.json`.
- `check:l10n` — `l10n/en.js` must contain only keys reachable from a static
  `t('<app>', '…')` call in `src/`, or a `$this->l10n->t('…')` in PHP.

When `en.json` holds keys neither reaches, the two cannot both pass. The
committed `en.js` passed the second **only because it was stale** — it did not
contain the dead keys. Regenerating it (the honest fix for the first check)
surfaced 113 of them and turned one red into another.

🔑 **The fix is to delete the dead keys from the `.json`, never to leave the
generated artefact stale.** But not wholesale:

⚠️**A KEY REACHED ONLY BY A DYNAMIC `t()` CALL LOOKS UNUSED AND IS NOT.** The
checker prints its own blind spot as "Unanalyzable t() calls — dynamic args,
skipped (N)". On opencatalogi two of three were
`t('opencatalogi', s.name)` on the Dashboard, translating OpenRegister chart
series names that arrive from an API. Deleting those would break translation at
runtime with nothing to report it. **Read every unanalyzable site and work out
its key domain before deleting anything.**

⚠️**The third "dynamic call" was a FALSE POSITIVE: the scanner matched a `t()`
signature inside a JSDoc comment** (`@param {function} t Translation function
t('opencatalogi', key, params).`). A regex over source does not know code from
prose.

🔑 **`grep <key>` is not the checker's definition of "used".** `"Category"`
appears in `lib/Controller/StatsController.php` twice, both times in a comment
and a CSV header row, neither a translation call. Grepping said 49 of 113 keys
were "in PHP"; running the checker's own regex said otherwise. **Reproduce with
the tool, not with a grep that answers a different question.**

🔑 **Before fixing an inherited red, re-measure it.** By the time I had the fix
ready another session had rebuilt the catalogues, and both checks passed on
development. Merging my branch would have re-introduced stale `.js` generated
from the older `.json`. A pristine `git clone --depth 1` of development plus
running both checks locally settled it in one step, and is also immune to the
local checkout being corrupted. See [[check-for-a-parallel-fix-before-building-one]].

## Case 3 — a manifest string pulled in opposite directions by two l10n checks

Adding the ADR-111 setup step's title and body to **both** `en.json` and
`nl.json` turned two apps red, in opposite directions:

- **larpinq `test:l10n`** — `en.json` defines the REQUIRED key set, so two new
  keys obliged **all 37 locale files** to translate them.
- **opencatalogi `check:l10n`** — flags keys in `en.js` that no `t()` call
  references. A manifest string is not a `t()` call, so all three read as
  **UNUSED**.

One demands the key be everywhere; the other demands it be nowhere. Neither is
wrong.

🔑 **The resolution: manifest strings go in `nl.json` ONLY.** That is also what
gate-99 (`manifest-l10n-coverage`) actually asks for — it looks up
`l10n/nl.json` and nothing else. `en.json` is the SOURCE catalogue governed by
`t()` extraction and locale parity, and a manifest string is neither extracted
nor parity-tracked, so it does not belong there.

Verified on all four apps that gained the step, each against its own scripts —
including the two that were still GREEN, so the rule is uniform and the next
locale added cannot reopen it.

⚠️ And the compiled catalogue is a separate artefact: `l10n/*.json` is the
source, the browser loads `l10n/*.js`. Translating only the JSON satisfies the
gate while still showing English to every real user.
→ [[a-check-that-reads-the-source-cannot-see-the-artifact]]
