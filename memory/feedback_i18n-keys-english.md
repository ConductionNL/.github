---
name: i18n-keys-english
description: i18n keys must be the English source string. Dutch (and other languages) provide translation VALUES only. Never use Dutch as the key.
metadata:
  node_type: memory
  type: feedback
  originSessionId: c0de378c-c133-476c-a2d7-7c3f8e7000f4
  hub: working-style
  visibility: public
---

For all Nextcloud apps in this workspace (pipelinq, shillinq, etc.), the i18n keys in `l10n/*.json` and `l10n/*.js` MUST be the **English source string**. Translations into Dutch (and any future locale) appear as VALUES only.

**Why:** User said this 2026-06-08 after observing agents add Dutch terms (`EMU-saldo`, `Niet-conform`, `Annuleringskosten`) as the KEY in both `en.json` and `nl.json`. Reason: the primary source language is English; using English keys means (a) translators can read code without speaking Dutch, (b) external translators on platforms like Transifex/Weblate can supply Dutch without needing to know the English fallback, (c) developers see English strings inline in templates and Vue code which matches the source-of-truth convention.

**How to apply:**
- In Vue/JS: write `t('shillinq', 'BBV compliance overview')`, not `t('shillinq', 'BBV-conformiteitsoverzicht')`.
- In PHP: same — `$this->l10n->t('Saving…')`, not `$this->l10n->t('Bezig met opslaan…')`.
- `l10n/en.json` keys = English source strings; values = English (often identical) or refined English.
- `l10n/nl.json` keys = the SAME English source strings; values = Dutch translations.
- For technical Dutch terms with no English equivalent (BSN, BTW, IBAN, KVK, BBV, KOR), keep them as the English-side key too (they're proper nouns / domain terms widely used in English-language financial software), e.g. `t('shillinq', 'BSN number')` → nl `'BSN-nummer'`, en `'BSN number'`.
- For policy-domain terms with no clean English (e.g., "kassakoppeling", "vakantiegeld", "afdrachtvermindering"), pick a clear English description as the key (`POS audit log`, `Holiday pay`, `Wage tax rebate`) — Dutch domain term goes in the nl.json value.
- When fixing existing files: rename Dutch keys → English keys; copy the Dutch values to nl.json; populate sensible English values in en.json.

**Trade-off:** Renaming keys breaks references everywhere they're used. Do it in one focused commit per spec/feature. Run `grep -rn "t('appname', 'OldKey')"` after rename to confirm no orphan references.

Related: [[always-fix-preexisting]] — when a build agent encounters Dutch-keyed l10n in an existing file, fix it as part of the touch.
