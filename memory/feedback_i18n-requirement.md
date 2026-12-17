---
name: i18n-requirement
description: All Conduction apps must always have Dutch and English i18n support as a minimum requirement
metadata:
  type: feedback
  node_type: memory
  hub: working-style
  visibility: public
---

All Conduction Nextcloud apps MUST support at least Dutch (nl) and English (en) translations.

**Why:** The apps target Dutch government organizations and international users. i18n is not optional — it's a baseline requirement for all apps.

**How to apply:** When creating or reviewing any new app or feature:
- Ensure `@nextcloud/l10n` import + Vue.mixin in main.js
- All `<script setup>` components must have their own `@nextcloud/l10n` import
- All user-facing strings wrapped with `t('appid', '...')` (frontend) or `$this->l10n->t('...')` (backend)
- `l10n/en.json` and `l10n/nl.json` must exist with all translation keys
- Use consistent terminology across apps (see `openspec/specs/i18n-dutch-translations/spec.md` for glossary)
