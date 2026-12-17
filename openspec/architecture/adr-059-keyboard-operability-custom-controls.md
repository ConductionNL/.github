# ADR-059: Keyboard Operability for Custom Interactive Controls

## Status
Proposed

## Date
2026-07-07

## Context

The accessibility lens of the 2026-07-07 fleet sweep found that where apps use
the shared `@conduction/nextcloud-vue` components, accessibility is generally
sound (`NcSelect` `input-label` compliance was clean almost everywhere — ADR-004
and `hydra-gate-nc-input-labels` are working). The failures cluster entirely in
**bespoke interactive controls that bypass the NC components**, and they share
one shape: a mouse-only interaction with no keyboard equivalent. Confirmed at
HEAD:

- **procest** — the Kanban `WorkflowBoard`'s only status-transition mechanism is
  mouse drag-and-drop; card Enter/Space only opens detail, never changes status
  (hard WCAG 2.1.1 failure on the primary interaction).
- **opencatalogi** — `PageContentForm` FAQ/content-block reorder and
  `GenericObjectTable` column reorder are pointer-only `VueDraggable` handles,
  no `tabindex`/`aria-label`/keydown.
- **docudesk** — anonymization upload trigger is a `<div @click>` + decorative
  fake-button with the real `<input type=file>` `display:none` (keyboard-
  unreachable); two sibling components already do it correctly with `NcButton`.
- **pipelinq** — 4 widgets use a bare `<div @click>` as the sole control
  (`ProspectWidget`, `ComplaintsOverviewWidget`, `ProjectWbsTree`,
  `FindClientWidget`).
- **openbuild** — 6 icon-only `NcButton`s with no `aria-label`
  (LifecycleEditor/WidgetEditor/RelationEditor/WalkthroughDesigner).
- **openconnector** — icon-only `TrashCanOutline` remove buttons, no `aria-label`.
- **nldesign** — vanilla-JS admin dropdown + 2 dialogs with no keydown/Escape,
  no `aria-modal`/`role=dialog`, no focus trap.
- **portaliq** — React portal SPA uses `window.prompt()` and unlabelled
  loading/disabled states.
- **doriath** (secret rows) and **planix** (Kanban task detail) — same
  keyboard-path gaps per sweep.

The existing a11y gate (`hydra-gate-nc-input-labels`) only covers the `NcSelect`
case. Nothing catches the broader "custom control with no keyboard path" family,
and two surfaces (nldesign vanilla-JS, portaliq React) fall entirely outside
ADR-004's Vue-scoped rules.

## Decision

### 1. Every interactive control has a keyboard path
Any element that responds to pointer interaction (`@click`, drag-drop, custom
menu, canvas hit-target) MUST be operable by keyboard: either it is a native
`<button>`/`NcButton`/`NcActionButton`, or it carries `role` + `tabindex="0"` +
a `keydown` handler for Enter/Space (and arrow keys for reorder/drag). Drag-drop
reordering and drag-based state transitions MUST have a keyboard-accessible
equivalent (move-up/down action, or arrow-key handler). WCAG 2.1 AA SC 2.1.1.

### 2. Icon-only controls have accessible names
An icon-only button/action MUST carry `aria-label` (or visible text). WCAG 4.1.2.

### 3. Prefer the shared component
Bespoke `<div @click>`/fake-button patterns are forbidden where an `NcButton`/
`NcActionButton` fits — the sweep repeatedly found a correct `NcButton` sibling
next to the broken hand-rolled one in the same app.

### 4. ADR-004's a11y rules extend to non-Vue surfaces
ADR-004's modal/dialog/combobox accessibility requirements (role, `aria-modal`,
focus trap, Escape-to-close, labelled controls) apply equally to vanilla-JS
(nldesign) and React (portaliq) public surfaces. Being outside the Vue/nc-vue
umbrella is not an exemption; if anything the public-facing React portal is
higher-stakes.

### Enforcement
- Extend the a11y gate family with `keyboard-operable-controls`: flag
  `.vue`/`.jsx` elements with `@click`/`v-on:click` (or a drag handler) on a
  non-interactive element (`div`/`span`/`li`) that lack `role` + `tabindex` +
  a keydown handler; and icon-only `NcButton`/`NcActionButton` without
  `aria-label`. Diff-scoped per ADR-020.
- Add a `window.prompt`/`window.confirm`/`window.alert` ban to the same gate
  (already forbidden for Vue per ADR-004; extend to `.jsx`).

## Consequences

- Per-app remediation changes already written this sweep: procest
  `kanban-board-keyboard-status-transition`, opencatalogi
  `keyboard-operable-reorder-controls`, docudesk
  `docudesk-upload-dropzone-keyboard-access`, pipelinq
  `keyboard-accessible-click-toggles`, openbuild
  `openbuild-icon-button-accessible-names`, openconnector
  `rule-editor-a11y-i18n-hardening`, nldesign
  `admin-panel-keyboard-accessibility`, portaliq
  `portal-spa-nl-design-system-styling`, doriath
  `keyboard-accessible-secret-rows`, planix
  `kanban-task-detail-keyboard-navigation`. (The prior review already opened
  launchpad `keyboard-accessible-widget-repositioning`.)
- The clean results elsewhere confirm the shared-component strategy works; the
  gate's job is to catch the bespoke escapes, not to re-police nc-vue.
