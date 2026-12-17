---
name: manifest-index-headeractions-and-form-dialog-slot
description: nc-vue index vs dashboard headerActions use DIFFERENT contracts; the built-in index Add CTA opens the GENERIC schema form — override it via the form-dialog slot
metadata:
  node_type: memory
  type: reference
  originSessionId: 697f3ca4-57d0-421c-9de3-1291eca2eea4
  hub: hub_patterns-openregister-and-ui
  visibility: public
---

🔥 **headerActions contract differs by PAGE TYPE** (verified beta.213, 2026-07-16):
- **`type:"dashboard"`** (`CnDashboardPage`): entries use `{ type: "open-form" | "refresh", register, schema, onSuccessRoute, ... }`. Refs: procest, larpingapp.
- **`type:"index"`** (`CnIndexPage`): entries use `{ handler: "navigate" | "emit" | <fn>, route, params, icon, id, label }`. `handler:"navigate"` needs `route`; unknown/absent handler → emit-only fall-through (button may render but do nothing, or get dropped). Ref: pipelinq.

**hermiq's bug:** AgentCatalog (a `type:index` page) declared headerActions with
`{ type:"open-modal", target:"agent-form" }` and `{ type:"open-page", target:"…" }`
— **neither contract**. So they silently didn't render; only the built-in "Add"
CTA showed. **hermiq-specific manifest authoring error, NOT a fleet renderer bug.**
Fix "Browse templates" → `{ handler:"navigate", route:"AgentTemplateGallery", icon, label }`.

🔥 **The built-in index "Add <X>" CTA opens the GENERIC schema form**, not your app's
rich modal. That generic form renders every schema property by type — a
`type:string` `icon` property becomes a **plain text input**, so a wired
`CnIconPicker` in the app's own modal is never reached (orphaned). The generic
form has **no schema-driven widget hint** in beta.213 (no `format`/`widget`/`x-ui`
→ CnIconPicker mapping) — that would be a genuine nc-vue enhancement.

**Two override mechanisms on `CnIndexPage` (don't confuse them):**
- `config.createOverride` (string → fn in customComponents; `CnPageRenderer`
  name-resolves it for index pages) fires `await createOverride(formData, ctx)`
  **INSTEAD of persisting** — it changes where data goes, the generic form STILL
  renders. Wrong tool for replacing the form UI.
- **`#form-dialog` slot** (scope `{ show, item, schema, close }`; `item=null` in
  create mode) **replaces the create/edit dialog entirely**. `CnPageRenderer`
  forwards `page.slots` (top-level, sibling of config) as scoped slots to the
  mounted page component (`#[entry.name]`), so declare
  `page.slots["form-dialog"]: "YourFormModal"` and have the modal accept
  `{ show, item, schema, close }`. This is how you make Add/Edit use your rich
  form (with the icon picker) instead of the generic one.

See [[dashboard-custom-widget-slots-placement]] (same page.slots-not-config.slots rule),
[[orphaned-capability-defect-class]] (green build, nothing invokes it),
[[ncvue-manifest-app-ui-gotchas]].
