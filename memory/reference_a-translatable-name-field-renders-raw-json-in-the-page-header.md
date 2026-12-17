---
name: a-translatable-name-field-renders-raw-json-in-the-page-header
description: "A schema property marked `translatable: true` that is also the objectNameField makes OpenRegister store the unresolved language map in @self.name, so the detail page headline renders `{\"nl\":\"...\"}` verbatim."
metadata:
  node_type: memory
  type: reference
  originSessionId: 7f52edaa-f610-4493-8e8f-48057a1330dd
  modified: 2026-09-03T09:51:09.167Z
  hub: or-gotchas
  visibility: public
---

Found 2026-09-03 on pipelinq's LeadDetail, whose header read
`{"nl":"Rijkswaterstaat - Onderhoudscontract software 2026"}`.

The object itself is fine. `lead.title` reads back as a clean string. It is
`@self.name` that holds the raw language map, and the detail-page header
renders `@self.name`.

**Cause:** `lead.title` declares `"translatable": true`, and the schema's
`configuration.objectNameField` is `title`. The name derivation copies the
stored value into `@self.name` WITHOUT resolving the translation first.

🔑 **The tell that confirms it rather than guessing:** dossiq's `case.title`
is NOT translatable and its case header renders cleanly, on the same nc-vue
version and the same page type. One flag is the whole difference.

🔑 **Sizing it is a two-line script, and worth running before proposing a
fix:** walk every schema in the register plus every `register.d` fragment and
count those whose `title`/`name` property is translatable. In pipelinq that
was **exactly one** (`lead.title`), which turns a scary-looking fleet bug into
a contained one.

The fix belongs in OpenRegister's `@self.name` derivation, not in the
consuming app — dropping `translatable` would remove a feature and would not
repair the already-stored bad `@self.name` values. Reported on pipelinq
PR #1741 rather than fixed there.

⚠️ `@self.description` was `"3"` on the same object, so the description
derivation is suspect too, but that was not chased.

Related: [[a-page-type-component-must-read-the-spread-props-not-page-config]],
[[display-string-is-not-the-stored-value]].
