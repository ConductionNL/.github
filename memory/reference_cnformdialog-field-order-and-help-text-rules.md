---
name: cnformdialog-field-order-and-help-text-rules
description: "nc-vue CnFormDialog (fieldsFromSchema) orders fields by a numeric `order`, else alphabetically; a description over 120 chars becomes an (i) popover cut to its first sentence; x-help forces the (i); inline create needs x-allow-create and the register passed in"
metadata:
  type: reference
  node_type: memory
  hub: hub_patterns-openregister-and-ui
  harvested_from: a2e60d1a-3f96-4267-9c36-db609fd6c69e.md
  harvest_run: 2026-10-26-0903
  visibility: public
---

Mapped 2026-10-06 (nc-vue 2.61 to 2.80) while fixing pipelinq's generated forms:
- **Order:** `fieldOverrides[key].order`, else the property's numeric `order`, else alphabetical (`localeCompare`). `x-order` and schema property order are ignored; table columns use the same rule. pipelinq puts all `order` values in one fragment, `register.d/99-zz-form-presentation.json`.
- **Help text:** the description is the helper line. Over 120 characters it becomes an (i) popover and the line is cut to the first sentence (`splitDescription`, which broke at "art."). `x-help` always shows the (i). Since 2.80 the description is no longer also the placeholder. Put developer-facing text in `x-notes`, not `description`, or users see schema jargon ("UUID reference to a ProductCategory object").
- **References:** a `$ref` field degrades to a uuid text box when the dialog gets no `register` (CnObjectListWidget's create dialog lacked it until #1327). `x-allow-create`, `x-fill-from`, `x-label-field` are read since #1327; the nested create form uses the app's page config/createOverride when the referenced schema matches a manifest page by slug, id or uuid (#1355; stored schemas reference by numeric id like `$ref: 28`).
- **Enum labels:** `x-enum-labels` render in forms, filters and plain cells; the badge cell widget ignored them until 2.78.

**How to apply:** if a generated form looks alphabetical, has uuid boxes or shows jargon, fix the schema keys above before writing a custom form.

Related: [[openregister-rejects-unknown-string-formats]] [[setup-wizard-and-form-rules-from-the-pipelinq-review]]
