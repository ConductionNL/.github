---
name: a-dashboard-hands-content-keys-to-widgets-as-attributes-and-they-override-the-widgets-own-props
description: "CnDashboardPage binds a widget's content keys as attributes as well as passing content, so a key named like a prop of the widget's root component falls through and beats the widget's own binding."
metadata:
  type: reference
  node_type: memory
  hub: hub_ui-layer-traps
  harvested_from: e7f5038b-4a0d-433d-b9dd-e4a887517d1d.md
  harvest_run: 2026-11-23-0900
  visibility: public
---

- Symptom (pipelinq werkplek, Oct 2026): the contact-moment button read "Save contact moment" on a Dutch screen although the catalogue, cnTranslate chain and copy() were all fine. Channel and outcome labels stayed Dutch.
- Cause: CnDashboardPage does `v-bind="registryWidgetBindings(item)"`, so `content.submitLabel` also arrives as an attribute. CnInteractionFormWidget declared only `content`, so the attribute fell through to its root CnFormWidgetBase, which has a `submitLabel` prop. In Vue 3 a fallthrough attribute wins over the widget's own `:submitLabel="registerLabel"`, so the manifest's English text overwrote the translation.
- Fix in nextcloud-vue #1677: `inheritAttrs: false` plus `v-bind="rootAttrs"` ($attrs minus the root's prop names). Later hosts (detail, index, sidebar; #1687) were changed to pass a widget only the keys it declares (`pickDeclaredProps`); a widget with inheritAttrs:false still gets every key.
- Audit of 76 widgets and 668 manifests found no other live collision; the rest are latent.
- Ruben approved the general fix (hosts pass a widget only the keys it declares) on 18 Oct 2026; lane L25 built it.
**Why:** the translate chain looked guilty for hours; the real cause was attribute precedence, invisible in a live probe.
**How to apply:** when a widget shows the manifest's raw text while siblings are translated, check whether the key is also a prop of the widget's root component and whether the widget sets inheritAttrs:false. Prove it with a jest spec that mounts the real chain (CnAppRoot > CnDashboardPage > widget), not a live probe that may not re-render.

Related: [[a-data-testid-lands-on-the-components-root-not-its-button]]
