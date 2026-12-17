---
name: three-detectors-for-one-question
description: "Measuring \"is this identifier still Dutch?\" took three instruments — the first blind exactly where the bug lived, the second unable to decide English — and real wordlists settled it"
metadata:
  node_type: memory
  type: reference
  originSessionId: f94c23e0-0538-41fe-9c72-076308ca19e6
  modified: 2026-08-14T16:25:32.155Z
  hub: hub_ci-probe-design
  visibility: public
---

Auditing the 2026-08-14 Dutch→English rename needed one number: how many
property names are still Dutch. Three instruments, two badly wrong.

| instrument | shillinq says | why it was wrong |
|---|---|---|
| token ∈ translation dictionary | **4** | The dictionary is the thing that FAILED. The broken names are built from `uitbesteed`, `derden`, `opbrengst`, `kwalificerende` — words it never knew. |
| token ∉ hand-written English vocabulary | **4446** | No word list I write decides what English is. It flagged `transaction`, `income`, `quantity`, `variance`. |
| real wordlists | **~230** | ✅ |

🔑🔥🔥 **An instrument built from the same source as the bug is blind exactly
where the bug lives — and it reports ZERO, which reads as a pass.** The
dictionary-based audit was not merely imprecise; its failure mode was
*confirming* the thing it should have refuted.

## What actually worked

```bash
npm i an-array-of-english-words   # 274,937
npm i an-array-of-dutch-words     # 164,174
```
A token is **Dutch** when the Dutch list has it and the English list does not.
Anything in neither is reported as **UNKNOWN**, never silently passed —
"not in either list" is not evidence of being English (it catches
abbreviations, `ggm`/`rvo`/`wbso`, and glued compounds).

✅ **Control, always:** `opbrengst`/`dienst`/`termijn` → DUTCH,
`transaction`/`settlement`/`allocation` → english. Without it I could not tell a
working detector from one matching nothing.

## The vocabulary-free trick that also worked

Before the wordlists, one question needed no vocabulary at all: **which tokens
survive UNCHANGED from the old name into the new one?** `aanbestedendeDienst →
contractingDienst` carries `dienst`; `belastingjaar → taxYear` carries nothing,
so it never appears however English-looking `tax` is or isn't. Compare the pair,
not the word.

## And a fourth: grepping a tool's output for a pattern it does not print

`./vendor/bin/psalm … | grep -cE "^ERROR"` returned **0** while CI's identical
psalm run reported **9 errors**. Psalm's console output does not start lines with
`ERROR`. Nine real defects read as a clean run, and I reported it as one.

✅ **Run the tool's own command and read its own summary line** — `psalm
--threads=1 --no-cache` prints `No errors found!` or `N errors found`. Where a
count is needed, assert the summary, not a guessed prefix.

⚠️ Same family: phpstan reported a MISSING CONFIG FILE
(`conduction/hydra-gates/quality-config/phpstan-base.neon`) after `vendor/` was
restored by copying from a checkout that lacked the package. A tool that cannot
load its rules does not print `0 errors`, but skimming for `[OK]` will not tell
you that either.

## Related traps from the same session

- ⚠️ **A "collision" check can be over-strict.** Property names are scoped per
  SCHEMA, so two names in different register files landing on one target is not a
  merge. Scope the check by file — and **log what it allows through**; a check
  that quietly relaxes itself is worse than one that refuses.
- ⚠️ **Style detection must read the SCHEMA name, not the migration map's LHS.**
  The map speaks in COLUMN names, always snake_case, so "was the original
  snake_case?" answers yes for every multi-word name. That turned
  `adviesAuthority` into `advice_authority` and produced two *false* collisions
  between a camelCase name and its own snake twin.
- ⚠️ **Postman stores a request body as a STRING**, so its JSON keys are ESCAPED
  (`\"aanbestedingId\":`). A plain `"key":` regex found **2 of 17** names and
  read as "the collection was almost fine already".
- 🔑 The count split that mattered: **INTRODUCED by this PR** (a defect, must fix
  before merge) vs **PRE-EXISTING on development** (untranslated surface, a
  separate tranche). shillinq: 168 vs 653.

See [[rename-crossing-boundaries]] for what the rename broke once the
measurement was right.
