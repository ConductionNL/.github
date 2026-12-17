---
name: leaf-first-no-duplication
description: Apps consume OR leaves; never build UI/export/audit/query that OR already provides
metadata:
  node_type: memory
  type: feedback
  originSessionId: ad29523e-cd5b-404e-8510-bb904a56590c
  hub: working-style
  visibility: public
---

**Rule:** Do not build app-specific UI for audit trails, export, querying, or filtering if OpenRegister already provides it.

**Why:** 2026-07 incident — procest replicated OR's audit trail UI and export in app code, duplicating maintenance surface and breaking the unity-of-data principle. OR is the fleet's unified query/filter/export platform; apps replicating it negates that architecture.

**How to apply:**
- **Before proposing a new admin page / audit view / export endpoint:** Check if OR already has it. If yes, remove it from the app and point admins to OR instead.
- **For user-facing features (export, search, bulk):** Implement in nc-vue so all apps benefit. Don't build them per-app.
- **For tender/procurement claims:** Say "queryable in OpenRegister" not "procest has an audit UI". Reference OR's capabilities, not replicated app-specific versions.
- **Code review:** Flag any new `src/views/admin/`, `src/dialogs/Audit*`, `*ExportController` that wasn't in the spec as potential duplication. Ask: "Could OR do this instead?"

**Examples of wrong approach:**
- ❌ Procest builds `AiAuditExportController` + `AiOversight` manifest pages — should remove, admins use OR
- ❌ App builds CSV export button — should be in nc-vue's `CnDataTable` or `CnIndexPage`
- ❌ App queries schema objects + renders list — should route to OR's native schema browser

**Examples of right approach:**
- ✅ Procest records audit entries to OR via `recordAuditEntry()` — done; admins inspect in OR UI
- ✅ App flags schema `exportable: true` in register — nc-vue renders the export button on the index page
- ✅ App marks schemas `searchable: true` — OR's unified search leaf surfaces them fleet-wide

**Related:** [[or-objectservice-api]] · [[or-app-register-config-and-magic-tables]]
