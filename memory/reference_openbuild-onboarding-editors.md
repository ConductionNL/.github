---
name: openbuild-onboarding-editors
description: "OpenBuild UI editors for setup wizard / walkthrough / support, and the virtual-app support-dialog fail-closed gotcha"
metadata:
  node_type: memory
  type: reference
  originSessionId: 747d1fed-881e-44ae-ba83-8b72e2264ea7
  hub: hub_platform
  visibility: public
---

OpenBuild's edit menu (CnOpenBuildEditButton) now configures all three first-run experiences from the UI, no JSON by hand: **Edit setup wizard** (CnEditSetupModal → manifest.setup), **Edit walkthrough** (CnEditWalkthroughModal → manifest.walkthrough, edits tours[0]), **Edit support & donation** (CnEditSupportModal → manifest.support). All three are nc-vue modals in `src/modals/`, internal (NOT barrel-exported, matching CnEditDataModal/CnEditFlowsModal), persisted via manifestModalDoneMixin → useManifestEditor diffManifest (setup/walkthrough/support are free-form top-level fields, not KEYED_ARRAYS, so they persist whole).

CnAppRoot.cnSupportConfig() merges `manifest.support` under the `supportDialog` prop, and `manifest.support.enabled === false` opts the dialog out. So the donation screen is fully manifest-configurable now (previously prop-only).

**Vue-2 reactivity gotcha (cost a rebuild):** lazily creating a brand-new top-level manifest field (`working.setup = {...}`) inside a computed is NOT reactive — added array items won't render. Init in `created()` with `this.$set(this.working, 'setup', {...})` instead. [[store-pattern]]

**Virtual-app support dialog is fail-CLOSED** (useSupportDialog server persistence): a virtual OpenBuild app (e.g. pet-store, appSlug `openbuild-pet-store`) has no `/apps/{slug}/api/preferences/...` endpoint, so the GET returns SPA index HTML, which is not a real "not seen" signal → the dialog stays hidden by design. It renders correctly when forced visible; the config flow is fine, only first-run auto-show can't resolve for virtual apps.

**Setup wizard gating:** only `phase==='setup'` (a *required*, unmet step) renders CnSetupWizard over the shell. Non-required steps don't auto-show. [[walkthrough-engine-adr043]] [[settings-foldout-mechanism]]

OpenBuild walkthrough seen-state = localStorage `cn-walkthrough-seen:<appId>` (NOT a server pref); set high to suppress OpenBuild's own getting-started tour while testing.

Deployed live as openbuild 0.5.58. Tutorial #24 "Onboard your users" + "page chrome" sections rewritten with real editor + live screenshots.

**Round-2 editor content (0.5.55–0.5.58):**
- **Support dialog fully configurable**: CnSupportDialog gained `title` + `buttons` props (per-button enable/label/url/variant/icon; built-in icons mapped, custom→CnIcon). CnEditSupportModal: title, body, avatar URL **+ Upload-image (data-URI)**, signature, per-button block (show-toggle after URL, label, url, style, icon). `buttonFor()` must guard `support.buttons` (undefined during close → render crash).
- **Sidebar tab content**: CnObjectSidebar BUILTIN_WIDGETS now includes `audit`→CnAuditTrailTab (plus data/metadata). CnEditSidebarModal added a per-tab **Content** select (none/data/metadata/audit) → writes `tab.widgets:[{type}]`. A "Logs" tab with audit content shows the object's real audit trail.
- **Setup config-fields**: CnEditSetupModal exposes `configKeys` (comma-separated) for `config-fields` steps; CnSetupWizard renders a field per key. BUT CnSetupWizard's config-fields `validateStep` ALWAYS calls saveConfig on Next → **404 on virtual apps** (no app config endpoint) → blocks advancing even when optional. Keep config-fields steps off virtual demos or use exported apps.
- **Actions/Settings render**: CnEditActionsModal writes `page.config.actions` → CnIndexPage `actions` prop = **per-ROW** action menu (not header). CnEditSettingsModal writes the gear-foldout items (click-to-edit popovers).
- **Walkthrough CSS targeting fixed (2 bugs)**: (1) editor stored selector under `target.ref` but CnWalkthrough.resolveTarget reads `target.selector` for kind:"selector" → now stores `selector`. (2) CnWalkthrough spotlight was ~header-height too low: `.cn-walkthrough` is position:fixed but a transformed ancestor becomes its containing block, so viewport rect coords mis-rendered → computeRect now subtracts `this.$el.getBoundingClientRect()` offset; also added settle-remeasure timers for post-mount layout shift.

**Virtual-app version model**: edit-button editors persist to the version the render shows (production via "Open app"); MCP tools default to `development`. To make an MCP/AI-added menu item visible on the rendered app, call upsertMenuItem with `versionSlug:"production"` OR open the dev render via `?_version=development`. [[or-agentic-ai-mcp-tools]]
