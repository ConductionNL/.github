---
name: a-registry-mounted-modal-with-an-open-prop-renders-nothing
description: "A dossiq modal opened through the manifest's open-modal path (CnAppRoot cnOpenModal mounts the registry component with the action's props and nothing else) rendered nothing when its root was `<NcModal v-if=\"open\">` with `open` defaulting to false: no warning anywhere, the click handler ran, the dispatcher was happy. Also: gate-1 checks `@license`/`@copyright` docblock TAGS in lib/*.php, not SPDX lines; gate-110 wants `<version>` in info.xml moved whenever a migration or repair step is added; phpmd's class complexity ceiling is 50 inclusive"
metadata:
  type: reference
  node_type: memory
  originSessionId: ed8de7fd-8775-4fc4-a96a-4bed77928131
  modified: 2026-09-13T17:16:59.544Z
  hub: hub_ui-layer-traps
  visibility: public
---

Learned 2026-09-13 on dossiq #2642 (documents live on the case).

**The silent modal.** `DocumentMetadataDialog` was written for a parent tab
that passed `:open="true"`. The tab went away; the manifest now opens it as a
`rowActions` entry of `type: open-modal`. That path (`CnFilesBrowser.runHostAction`
→ injected `cnDispatchAction` → `CnAppRoot.cnOpenModal`) mounts the registry
component with `{fileId, fileName, path}` and no `open`. With
`<NcModal v-if="open">` and `open: { default: false }` the component mounted,
its watcher never fired, no fetch went out, no warning printed. In the
browser the menu item just closed. Vitest was green because the spec passed
`open: true` itself.

**How to apply.** A registry-mounted modal is open by being mounted: no `open`
prop, load in `created()`, close by emitting `close`. When a modal spec mounts
with `open: true`, add one case that mounts it with only the action's props.
Verify a manifest action in the browser, not from the dispatcher's silence: the
dispatcher only warns on a missing registry entry or a wrong kind, never on a
component that renders nothing. In production builds Vue exposes neither
`__vue__` nor `__vueParentComponent`, so a capture-phase listener on the menu
item plus a `console.warn`/`fetch` wrapper is the cheapest probe.

**Two gates on the same PR.** gate-1 (`spdx-headers`) greps `lib/**/*.php` for
`^\s*\*\s*@license\s` and `@copyright` docblock tags; SPDX comment lines do not
satisfy it, so a new class needs the fleet header (`@author`, `@copyright 2026
Conduction B.V.`, `@license EUPL-1.2 https://joinup.ec.europa.eu/...`). gate-110
(`migration-version-bump`) fails when `lib/Migration` or `lib/Repair` gains a
step and `appinfo/info.xml` `<version>` did not move against the base; bump it
`0.4.N+1-unstable.<utc timestamp>` and expect a conflict with the next release
bump PR (resolve above both). phpmd `ExcessiveClassComplexity` fires AT 50, not
above it; a shared find-by-id helper took the store from 50 to 45.

Related: [[reusing-the-files-app-outside-the-files-page]],
[[an-account-switch-wipes-the-session-scratchpad]],
[[a-deleted-widget-can-take-a-side-effect-with-it]].
