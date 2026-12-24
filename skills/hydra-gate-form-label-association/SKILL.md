---
name: hydra-gate-form-label-association
description: Generalises gate 12 (NcSelect-only) to every form input shape — `input`, `textarea`, `NcTextField`, `NcCheckboxRadioSwitch`, `NcRichContenteditable`, `NcInputField`. Each must have an associated label via a `label` with `for=`, `aria-label`, or (for NC components) the component's `label` / `inputLabel` prop. WCAG 2.2 AA SC 1.3.1 (Info and Relationships) and 3.3.2 (Labels or Instructions).
metadata:
  category: Hydra pipeline gate
  tags: [hydra, mechanical-gate, frontend, a11y, wcag]
---

## Hard rule

Every form input element MUST have a programmatically-associated label. Pass conditions:

1. **`<input>` / `<textarea>`** — has `aria-label` / `aria-labelledby` OR an `id=` attribute matched by a `<label for="...">` somewhere in the file. Non-labelled input types (`hidden`, `submit`, `button`, `reset`, `image`) are skipped.
2. **`<NcTextField>` / `<NcCheckboxRadioSwitch>` / `<NcRichContenteditable>` / `<NcInputField>`** — has the component's documented label prop (`label` / `:label` / `inputLabel` / `:input-label`) OR an explicit `aria-label`.

Without a label, screen readers announce the input as just "edit text" with no purpose.

## Fix action

1. **`<input>`** — pair with a `<label>`:
   ```vue
   <label for="email">{{ t('appid', 'Email address') }}</label>
   <input id="email" type="email" v-model="email" />
   ```
2. **NC components** — use the documented prop:
   ```vue
   <NcTextField :label="t('appid', 'Name')" v-model="name" />
   <NcCheckboxRadioSwitch :checked.sync="enabled" :label="t('appid', 'Enable notifications')" />
   ```
3. **Don't use placeholder text as the label** — placeholders disappear on focus, fail SC 3.3.2, and have poor contrast in most themes.

## Related orchestrator gate

`scripts/run-hydra-gates.sh` stage `form-label-association` runs the same check at gate index 40. Companion to gate 12 (`nc-input-labels`, NcSelect-only) — together they cover the full form input surface.

## Verification

- [examples/pass.log](examples/pass.log)
- [examples/fail.log](examples/fail.log)
