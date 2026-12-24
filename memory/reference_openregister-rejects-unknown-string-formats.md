---
name: openregister-rejects-unknown-string-formats
description: "OpenRegister checks a schema property's `format` against a fixed list on import and refuses the whole schema on an unknown one (\"Invalid string format\"); only `format: user` works for user pickers, other nc-vue pickers go through manifest fieldOverrides.widget"
metadata:
  type: reference
  node_type: memory
  hub: or-gotchas
  harvested_from: a2e60d1a-3f96-4267-9c36-db609fd6c69e.md
  harvest_run: 2026-10-26-0903
  visibility: public
---

2026-10-07, pipelinq forms lane: putting nc-vue picker formats (`nc-user`, `nc-group`, `language`, `timezone`) into schema properties made OpenRegister reject about 40 schemas on `occ upgrade` with "Invalid string format". A rejected schema is not imported at all, so the failure shows up as missing or stale schemas, not as a form glitch.

What works:
- **User fields:** `format: user` is on OpenRegister's list and nc-vue renders it as a Nextcloud user picker (about 40 user-id properties across client, lead, crmTask, ticket and POS schemas use it).
- **Group, language, timezone:** declare them in the app manifest instead, `fieldOverrides.<key>.widget: group | language | timezone` on the page; nc-vue honours the widget from overrides as well as from `format`.
- Defaults such as `x-default: current-language` / `current-timezone` are `x-` keys and pass the import.

**How to apply:** before adding any `format` value to a register JSON, check it is a standard JSON-schema format or `user`; run the import (occ upgrade or the provision action) and count schemas afterwards, because the refusal is easy to miss.

Related: [[cnformdialog-field-order-and-help-text-rules]] [[manifest-schema-ref-must-be-slug]]

- Conflicting observation, 30 Sep 2026 (larpinq lane 5, #781): `check:register` refused `format: user` on the character writer field. The lane reported that "OpenRegister has no `format: user`; it would have dropped the whole character schema at import", and the writer became a plain string.
- Either `user` was added to OpenRegister's list later, or the app-local check:register list differs from OpenRegister's. Check the installed OR version's format list, and count schemas after import, before relying on `format: user`.
