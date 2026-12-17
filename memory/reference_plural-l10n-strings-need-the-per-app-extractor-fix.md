---
name: plural-l10n-strings-need-the-per-app-extractor-fix
description: "Fleet l10n build scripts are per-app copies with no canonical source; keepiq #956 fixed plural extraction (`_singular_::_plural_` entries seeded per locale) and the same broken script remains in about 14 other apps."
metadata:
  type: reference
  node_type: memory
  hub: hub_platform
  harvested_from: 04fa8868-461a-4079-b45e-0ed8f9674db5.md
  visibility: public
---

keepiq, 2026-10-03: `n()` plural strings rendered wrong ("1 team folders") because the app's l10n extractor did not emit plural entries. Lane G3 fixed keepiq's copy in keepiq #956 (new `tests/vitest/l10n-plurals.spec.js` fails on the old extractor). After #956 a plural string is stored as a `_singular_::_plural_` entry and must be seeded in every locale catalogue with the right number of forms; the module exposes `npluralsOf`, `pluralKey` and `browserKnows` for that, so use them rather than guessing a locale's plural count.

The script is copied per app: neither `ConductionNL/.github` nor hydra has a canonical one. The PR listed the apps still carrying the unfixed copy: decidesk (decidiq), docudesk (filinq), hermiq, larpingapp, openbuild, opencatalogi, openconnector (integriq), pipelinq, portaliq, shillinq, softwarecatalog (stackiq), zaakafhandelapp, nldesign (thematiq) and more (the list was cut off in the transcript).

**How to apply:** when an app shows a plural as a fixed string, port keepiq #956's extractor change and its spec, then seed the plural entries per locale. A merge that touches l10n catalogues is resolved by the union helper (`apply.py`), then `node scripts/build-l10n-js.js`.

Related: [[nc-l10n-placeholder-params-and-fake-drift]]

- dossiq, about 11 Sep 2026: three notification subjects written with `IL10N::n()` would have shown English to every Dutch reader, because the catalogue held no plural entries. They were rewritten as phrasing that reads correctly at both one and twenty. Until an app's extractor writes plurals, prefer count-neutral phrasing over `n()`.
