---
name: core-button-css-outranks-scoped-rules
description: "Nextcloud server.css paints every plain <button> on :hover/:focus with the primary light tone and a 3px end margin at specificity (0,2,1), beating a Vue scoped single-class rule; and --color-*-hover are solid-button hover shades, not soft pill grounds"
metadata:
  type: reference
  node_type: memory
  hub: hub_ui-layer-traps
  visibility: public
---

**1. Core button CSS beats scoped rules (found 2026-10-29, PQ-C7).** `core/css/server.css` styles every `button:not(.button-vue, [class^="vs__"])`: `:hover` and `:focus` get `background-color: var(--color-primary-element-light-hover)`, and the plain state gets `margin: 3px; margin-inline-start: 0`. The selector scores (0,2,1). A Vue scoped rule `.my-option[data-v-x]` scores (0,2,0) and LOSES. Symptom: a hand-built segmented control or switch option turns light blue after it is clicked (it keeps focus) and the options stand 5px apart instead of 2px (pipelinq SendMessageModal, board PqBerichtSturen; the measurement read "optionGround 220,230,242").
Fix: prefix the parent class (`.switch .switch__option`, (0,3,0)) for the base, the chosen and the `:hover/:focus` states (pipelinq cd7053399). Probe tip: a rule injected without the `data-v` attribute scores lower than the shipped one, so a probe can falsely show the margin still winning.

**2. `--color-success-hover`, `--color-warning-hover`, `--color-error-hover` are NOT soft grounds.** They are the hover shades of Nextcloud's solid status buttons: on :8080 the green one is 189,235,192 and the red one so dark that dark-red ink on it was unreadable (PqForecast "Verplaatst uit toezegging"). For a pill or note ground use the nc-vue board tokens with the board values as fallbacks: `--cn-board-success-tint, #e7f3ea` / `--cn-board-success-ink, #1e6b2a`, `--cn-board-notice-bg, #fff4de` / `--cn-board-notice-ink, #7a4f00`, `--cn-board-red-tag-ground, #fcedec` (pipelinq 3eb96c491, 7de5edcc1).

Related: [[hub_ui-layer-traps]]
