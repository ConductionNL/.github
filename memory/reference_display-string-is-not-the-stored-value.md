---
name: display-string-is-not-the-stored-value
description: "Translating an enum label silently broke colour lookup, chrome strings, and four e2e assertions — every surface that renders a stored value must be changed together"
metadata:
  node_type: memory
  type: reference
  originSessionId: cfdfe0e2-fd43-4091-800b-b816ea6eb5f1
  modified: 2026-08-22T18:12:58.759Z
  hub: hub_blast-radius
  visibility: public
---

🔴🔥 **THE STRING A USER READS IS NOT THE VALUE THE SYSTEM STORES — and a codebase that conflates them breaks in places no "is it translated?" check looks.** humaniq 2026-08-22: making schema enums render translated labels surfaced five separate defects, each silent.

**1. A colorMap keyed on the LABEL loses every colour the moment the label is translated.** `CnStatusBadge` resolved its variant by looking `label` up in `colorMap`. Translate the label → no map entry matches → falls back to `variant` → the badge still renders, just grey. Nothing errors. Fixed with a `colorKey` prop (raw value) separate from `label` (display). **🔑 A lookup keyed on display text is a latent bug the day display text becomes translatable.**

**2. Chrome strings belong to the LIBRARY catalogue, schema nouns to the HOST catalogue.** I routed `'Add {type}'` through the injected `cnTranslate` (bound to the app's id). No app catalogue carries a library string, so it fell through: the Dutch instance read **"Add Urenboeking"** — noun translated, sentence not. Correct split: `t('nextcloud-vue', 'Add {type}')` for the sentence, `cnTranslate(schema.title)` for the noun. CnFormDialog's "Create {title}" already did it right.

**3. A template literal is invisible to every catalogue check.** `menu-name="Actions"` in CnActionsBar rendered "Actions" beside a fully Dutch toolbar — while the library catalogue had carried "Acties" all along. Nothing was missing; the string never asked. **🔑 grep for bare attribute literals; a l10n gate only sees strings that reach a translate call.**

**4. Not every surface got the memo.** Form dropdown and table badge translated; the DETAIL page's `CnObjectDataWidget` still showed `submitted` while the list beside it read "Ingediend" — one object, two spellings. Found by CI, not by looking.

**5. e2e that assert the RAW code re-pin the defect.** `toContainText('draft')` passed only while the bug existed. Once labels translate it fails — and "fixing" it by loosening the assertion would restore the bug. Assert the label AND `.not.toContainText(rawCode)`.

## The enabling mechanism

Enum values are **stored contract values**, and in this fleet many are Dutch (`ingediend`, `gepubliceerd`, `kantoor`). There is no English source key to build a catalogue on, and an ENGLISH session reads the Dutch code. Renaming them is a data migration. Solution: `x-enum-labels` on the property maps stored code → English label; the catalogue translates the label. One declaration, read by `fieldsFromSchema` / `CnCellRenderer` / `filtersFromSchema` / `CnObjectDataWidget`. Shipped in @conduction/nextcloud-vue **2.14.0 / 2.14.1**.

## Also learned

- 🔴 **A squash-merge makes the branch's commits look unmerged forever.** `git log origin/main..branch` listed five commits already in `main` by content; I nearly opened a duplicate PR. Verify by CONTENT — `git cherry-pick` reporting "empty", or grep the published tarball.
- 🔴 **Rewriting copy can break a test that pins a claim.** `IntegrationAccountSchemaTest` asserts a description contains "does not" / "enforce" / "rbac" — a security statement. My friendlier rewrite dropped two of three. Before a mass copy edit, `grep -rn "assertStringContainsString.*description" tests/`.
- `x-notes` is this repo's existing key for developer rationale that must NOT render in a form. Use it rather than inventing a second name — check for a convention before adding one.

Related: [[the-accepted-grammar-must-be-the-executable-one]], [[the-instrument-reported-success-four-times]]
