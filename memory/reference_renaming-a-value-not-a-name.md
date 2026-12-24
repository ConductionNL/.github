---
name: renaming-a-value-not-a-name
description: "Renaming a stored VALUE (inkomend→inbound) differs from renaming a property — the same word can live in two vocabularies, and the dangerous half is the READ"
metadata:
  node_type: memory
  type: reference
  originSessionId: ed6daf19-d045-46b0-b960-6a16988be8ce
  modified: 2026-08-14T22:20:49.707Z
  hub: hub_blast-radius
  visibility: public
---

Measured 2026-08-14/15 renaming procest's `direction` values
(`inkomend`/`uitgaand`/`intern` → `inbound`/`outbound`/`internal`) and adopting
nc-vue's shared BSN validator in pipelinq.

## 🔴🔥🔥🔥 THE SAME WORD CAN BE TWO VOCABULARIES

`intern` is an app-owned **direction** value *and* a value of the statutory ZGW
**`vertrouwelijkheidaanduiding`** enum (`openbaar`, `beperkt_openbaar`,
`intern`, `zaakvertrouwelijk`, `vertrouwelijk`, `confidentieel`, `geheim`,
`zeer_geheim` — `ZgwRulesBase::VERTROUWELIJKHEID_LEVELS`). The statutory set is
**exempt** from the vocabulary rule.

🔑 **Scope the migration to the COLUMN, never to the word.** A word-based
rewrite would have corrupted every confidentiality field in the install. Two
tests pin the column, and the control (`COLUMN = 'vertrouwelijkheidaanduiding'`)
turns the suite red.

## 🔴🔥🔥 THE DANGEROUS HALF OF A VALUE RENAME IS THE READ

`findOutboundByReferentienummer()` filtered on `'uitgaand'`. Switching it to
`outbound` alone means a row written before the migration returns **null, not
an error** — and the caller reads null as "no outbound message to confirm", so
a StUF Bv01 confirmation is **dropped silently**. Keep a transition fallback;
`findOne()` takes scalar filters, so it cannot be an `IN`.

## Value vs property migrations differ

A **property** rename is DDL: OpenRegister gives each schema property a real
snake_cased column in `oc_openregister_table_{register}_{schema}` and
MagicMapper **never renames** → `RenameDutchDeadlineColumns`. A **value**
rename changes no schema — only strings inside an existing column.

⚠️ Both must resolve registers by slug **PREFIX**: this install carries
`procest` (17) *and* `procest-default` (2424); one exact slug migrates half the
rows and reports success. ⚠️ 105 shard tables across the fleet have a
`direction` column — pipelinq, decidesk, shillinq, scholiq, openconnector. A
procest step rewriting those edits another app's data.

## The coverage ratchet is right about new classes

Adding the step added **92 statements** with **5 covered** → coverage fell
0.05% vs merge base and CI failed with **no failing test**. My tests inspected
constants through reflection and never drove `run()`. Fix: drive `run()`
against mocked SQL and assert the statements issued. ⚠️ no xdebug/pcov in the
dev container, so the percentage is CI-measured only.

## l10n: the checker and the runtime read different files

pipelinq's `check-l10n.js` validates **`l10n/en.json`**; Nextcloud loads
**`l10n/<lang>.js`**. 🔑 **A json-only edit passes CI and still shows an
untranslated English sentence to Dutch users.** Update `.js` *and* `.json`, for
`en` *and* the target language. Catalogues are alphabetically sorted — insert
in order.

⚠️ An `old_string` that ends mid-line can eat the following space: my `nl.js`
edit joined `"worden gemarkeerd"` into `"wordengemarkeerd"`. Read the bytes
back with `cat -A`; the final diff should be insertions only.

## npm rewrites an exact pin to a caret

`npm install pkg@2.2.0-vue3.21` rewrote the pin to `^2.2.0-vue3.21`. On a
**prerelease line that caret can resolve to a non-vue3 `2.x` build.** Restore
the exact pin after installing.

⚠️ Two validators rarely share a result shape: `isFormalValid` vs
`isFormallyValid`, and `errorMessage` vs none. A direct swap leaves both
**`undefined`** — no crash — so the panel marks every valid BSN as an error and
says "passes" for an invalid one. See [[two-forms-of-publicpage]] for
the same undefined-reads-as-falsy shape.
