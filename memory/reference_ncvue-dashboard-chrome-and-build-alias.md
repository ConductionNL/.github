---
name: ncvue-dashboard-chrome-and-build-alias
description: CnWidgetWrapper chrome=nc-dashboard variant matches native NC dashboard; CRITICAL launchpad webpack reads ../nextcloud-vue/src (NOT node_modules dist)
metadata:
  node_type: memory
  type: reference
  originSessionId: f3a1fe63-be5a-4305-b0f1-e8e204a3bca0
  hub: hub_platform
  visibility: public
---

**CRITICAL BUILD GOTCHA (cost ~6 rebuilds 2026-06-22):** launchpad's `webpack.config.js` aliases `@conduction/nextcloud-vue` → `../nextcloud-vue/src` when that path exists (`useLocalLib`). So **injecting built dist into `launchpad/node_modules/@conduction/nextcloud-vue/dist/` does NOTHING** — webpack reads the **main nextcloud-vue repo working-tree SOURCE**, not node_modules, not the dist. To make a launchpad build pick up an nc-vue change you MUST have the change in `apps-extra/nextcloud-vue/src/` (the main repo working tree). When the change lives on a branch/worktree (e.g. off beta to dodge a concurrent agent), bring it into the main working tree with `git checkout <sha> -- src/components/<C>/<C>.vue` before `npx webpack`. Verify it landed: `grep -o "<marker>" js/launchpad-main.js | wc -l` AND check the runtime prop via browser (`el.__vue__.$options.props` has the new key) — a string match in the bundle can be just CSS, not the compiled prop/binding. (The earlier CnNcWidgetWidget {widget} fix "worked via dist inject" only because I'd ALSO edited the main src.)

**Native-dashboard chrome match (user: launchpad widgets must look exactly like /apps/dashboard, same tokens, user-overridable):** Native `.panel` tokens = bg `var(--color-main-background-blur)` + `backdrop-filter: var(--filter-background-blur)`, radius `var(--border-radius-container-large)` (16px), no border/shadow; `.panel--header` padding 16px; `h2` 20px/700; icon 32px + 16px gap; `.panel--content` margin `0 16px 16px`.
- **nc-vue `CnWidgetWrapper`**: added opt-in `chrome` prop (`'default'|'nc-dashboard'`, default off → non-breaking). `chrome="nc-dashboard"` → `.cn-widget-wrapper--nc-dashboard` class applies those tokens (combined selector `.cn-widget-wrapper.cn-widget-wrapper--nc-dashboard` to beat base specificity). `styleConfig` inline overrides still win → user-overridable.
- **nc-vue `CnNcWidgetWidget`**: its OWN header (used for nc-widgets since launchpad suppresses CnWidgetWrapper's header) restyled to native (16px header, 32px icon, 16px gap, 20px/700 title, content `0 16px 16px`). It's the NC-widget renderer, so native-by-default is correct globally.
- **launchpad**: `WidgetWrapper.vue` passes `:chrome="wrapperChrome"` (= `'nc-dashboard'` for non-chromeless card widgets) + `:flush` for nc-widgets (so CnNcWidgetWidget owns the content inset). `Views.vue` `:deep(.grid-stack-item-content:has(.cn-widget-wrapper--nc-dashboard))` → transparent (the card's own blur panel is the only background; was `--border-radius-large`=8px frosted grid item before, causing double bg + wrong radius).

**SHIPPED 2026-06-22:** nc-vue beta `8dc335a1` (CnWidgetWrapper chrome variant `7dab476b` + CnNcWidgetWidget header `8dc335a1`); launchpad development `3b2e6f25`; docudesk development `eeaed363` (removed the Anonymization greeting intro — it was docudesk-owned content `AnonymizationDashboardWidget.vue`+`AnonymizationWidget.vue`, not launchpad's). All live-verified on :8080 (6 nc-dashboard cards, header/card tokens match native exactly, greeting gone). Built nc-vue chrome change in an isolated worktree off `origin/beta` (`/tmp/ncvue-chrome`, node_modules symlinked) to avoid a concurrent agent rapidly committing to feat/dashboard-embeddable. See [[ncwidget-callback-arg-shape-fix]].
