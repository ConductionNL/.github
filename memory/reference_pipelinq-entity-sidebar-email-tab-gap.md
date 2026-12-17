---
name: pipelinq-entity-sidebar-email-tab-gap
description: Why the email leaf has no tab on pipelinq lead/contact sidebars — manifest open-enum mode ignores schema linkedTypes
metadata:
  node_type: memory
  type: reference
  originSessionId: cac89e9f-23e1-435c-9c7e-4008f9279b30
  hub: hub_patterns-openregister-and-ui
  visibility: public
---

The pipelinq **lead/contact detail sidebar shows Deck/Flow/Time/Knowledge/Forms but NO Email tab**, even though the live lead schema (register 16, schema 62) has `linkedTypes: ["mail"]` + a `mailObjectTemplate`. Root cause (confirmed 2026-06-30):

- `CnObjectSidebar` (nextcloud-vue/src/components/CnObjectSidebar/CnObjectSidebar.vue) has 3 modes: registry, legacy-hardcoded, and **open-enum** (consumer passes an explicit `tabs` array + `use-registry="false"`).
- pipelinq uses **open-enum** (src/App.vue: `:tabs="objectSidebarState.tabs"`, `:use-registry="false"`). So tabs come ONLY from the page manifest's `config.sidebar.tabs` array — **the schema's `linkedTypes` is ignored by the renderer** (it's only backend validation in openregister's `LinkedEntityService::legacyLinkedTypeIds()`).
- pipelinq's `src/manifest.json` LeadDetail page lists deck/flow/time-tracker/xwiki/forms tabs and **simply omits an email tab** → no email surface on the lead.
- **`mail` vs `email` id mismatch:** the OR leaf provider + the nc-vue builtin integration are id `email` (nextcloud-vue/src/integrations/builtin/email.js). `mail` is only a legacy backend alias and is NOT mapped to `email` for the frontend tab renderer.

**Fix:** add an `email` tab (id `"email"`, NOT `"mail"`) to the LeadDetail (and contact) `config.sidebar.tabs` in pipelinq/src/manifest.json, pointing at the email leaf component. Optionally migrate the schema's `linkedTypes` to `["email"]` for consistency (not required for the UI fix). Backend plumbing already exists — see the OR email leaf provider + `oc_openregister_email_links`.
