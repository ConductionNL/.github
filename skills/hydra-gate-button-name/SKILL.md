---
name: hydra-gate-button-name
description: Detect `NcButton` and `button` tags with no text content AND no `aria-label` / `aria-labelledby` / `title` attribute — invisible to screen readers (announced as just "button"). Common shape — icon-only buttons, an `NcButton` wrapping only a `CloseIcon`. WCAG 2.2 AA SC 4.1.2 (Name, Role, Value).
metadata:
  category: Hydra pipeline gate
  tags: [hydra, mechanical-gate, frontend, a11y, wcag]
---

## Hard rule

Every `<NcButton>` / `<button>` in a Vue template MUST have an accessible name. One of:

1. Text content between the open and close tags (`<NcButton>Save</NcButton>`).
2. A Vue interpolation in the body (`<NcButton>{{ saveLabel }}</NcButton>`) — dynamic, treated as having a name.
3. An `aria-label` / `:aria-label` / `aria-labelledby` attribute.
4. A `title` attribute (last-resort fallback — visible tooltip + accessible name).

Icon-only buttons (`<NcButton><CloseIcon /></NcButton>`) fail this — screen readers announce them as just "button" with no purpose.

## Check

```bash
# See run-hydra-gates.sh gate 39 — uses a Python regex pass over the
# flattened-Vue source to match <NcButton>...</NcButton> and
# <button>...</button> pairs.
```

## Fix action

For each FAIL line:

1. **Icon-only button** — add `aria-label` via translated string:
   ```vue
   <NcButton :aria-label="t('appid', 'Close')" type="tertiary">
     <template #icon>
       <CloseIcon :size="20" />
     </template>
   </NcButton>
   ```
2. **Text button missing visible text** — add the visible text content (this is almost always the right fix; it benefits all users, not just AT users).
3. **Don't use `title=` as the primary fix** — tooltips have UX problems (don't show on keyboard focus by default; mobile users can't see them). Use `aria-label` instead.
4. Re-run the check.

## Related orchestrator gate

`scripts/run-hydra-gates.sh` stage `button-name` runs the same check at gate index 39. Pairs with axe-core (`button-name` rule) at gate 33 — the static gate catches it at PR time; axe-core re-verifies at runtime.

## Verification

- [examples/pass.log](examples/pass.log)
- [examples/fail.log](examples/fail.log)
