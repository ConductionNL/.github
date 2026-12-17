---
name: hydra-gate-aria-hidden-focusable
description: Detect elements with `aria-hidden="true"` that are ALSO focusable — either via a native focusable tag (a `button`, an `input`, an `a` with `href`, etc.), an explicit `tabindex`, or an interactive `role` attribute. The element is hidden from assistive tech but still in the tab order, so keyboard users land on a control that screen readers don't announce — focus on "nothing." WCAG 2.2 AA SC 4.1.2 (Name, Role, Value).
metadata:
  category: Hydra pipeline gate
  tags: [hydra, mechanical-gate, frontend, a11y, wcag]
---

## Hard rule

An element MUST NOT have both `aria-hidden="true"` AND a focusable mechanism. Pick one:

- **Hide from AT and from focus** — `aria-hidden="true"` plus the element is removed from the tab order (no `tabindex`, no interactive `role`, not a native focusable tag).
- **In the tab order and announced** — drop `aria-hidden="true"`; if the element shouldn't be activated, also remove the interactive role / native focusable nature.

The forbidden combination causes keyboard users to land on an element that screen readers don't announce. Focus visibly moves but the announcement is empty or stale — disorienting and breaks WCAG 2.2 AA SC 4.1.2 (Name, Role, Value).

## Purpose

This is one of the most-cited axe-core violations across the European-government web surface — the rule id is `aria-hidden-focus` (impact: serious). Static-time detection beats waiting for the rendered DOM:

1. **Builder mistakes** — a developer adds `aria-hidden="true"` to a parent wrapper to hide a "secondary" action, forgetting that the inner `<button>` is still in the tab order.
2. **Component composition** — a component that ships `tabindex="0"` internally gets `aria-hidden="true"` placed on it by a consumer trying to hide it from AT. Both are wrong; the parent should hide the whole subtree with `v-if` instead.
3. **Decorative-looking icons** — `<a href @click aria-hidden="true">` on a link with an icon-and-no-text. The link is still tabbable. Either the link is real (drop aria-hidden) or it's decoration (drop the href).

The gate catches all three shapes before they ship.

## Check

```bash
# Scans .vue files for opening tags that combine aria-hidden="true" with
# any focusable mechanism: native focusable element, tabindex attribute,
# or an interactive role= value.
find src -name '*.vue' 2>/dev/null | while IFS= read -r vue; do
    flat=$(tr '\n' ' ' < "${vue}")
    echo "${flat}" \
        | grep -oE '<[a-zA-Z][a-zA-Z0-9-]*\b[^>]*aria-hidden[[:space:]]*=[[:space:]]*"true"[^>]*>' \
        | while IFS= read -r tag; do
            # ... (full focusable-detection logic — see run-hydra-gates.sh)
            echo "${vue}: ${tag}"
        done
done
```

Component wrappers (PascalCase tag names like `<NcButton>`, `<NcAvatar>`) are excluded — their internal a11y wiring is the component's responsibility, not the consumer's.

## Fix action

For each FAIL line:

1. **Hide the whole subtree instead of marking it `aria-hidden`** — `v-if` removes the element from the DOM entirely; tab order updates correctly:
   ```vue
   <!-- BEFORE — hidden from AT but still tabbable -->
   <div aria-hidden="true">
     <button @click="secondaryAction">Secondary</button>
   </div>

   <!-- AFTER — gone from both AT and tab order -->
   <div v-if="showSecondary">
     <button @click="secondaryAction">Secondary</button>
   </div>
   ```
2. **Drop `aria-hidden` if the element should be announced** — if it's a real control, give it an accessible name and let AT see it:
   ```vue
   <!-- BEFORE -->
   <button @click="close" aria-hidden="true">
     <CloseIcon :size="24" />
   </button>

   <!-- AFTER -->
   <button @click="close" :aria-label="t('appid', 'Close')">
     <CloseIcon :size="24" />
   </button>
   ```
3. **Drop the focusable mechanism if the element is decorative** — icons paired with text labels don't need to be focusable themselves:
   ```vue
   <!-- BEFORE -->
   <span role="button" tabindex="0" aria-hidden="true" @click="…">
     <ChevronIcon /> Expand
   </span>

   <!-- AFTER — wrap the whole thing in a real button -->
   <button @click="…">
     <ChevronIcon aria-hidden="true" />
     Expand
   </button>
   ```
4. Re-run the check.

## Related orchestrator gate

`scripts/run-hydra-gates.sh` stage `aria-hidden-focusable` runs the same check at gate index 37. Pairs with axe-core rule `aria-hidden-focus` (gate 33) — static catch + dynamic re-verification.

## Verification

Sample gate output is in [examples/](examples/):
- [examples/pass.log](examples/pass.log) — what stdout looks like when this gate is green on the diff
- [examples/fail.log](examples/fail.log) — what stdout looks like when this gate finds a violation; per-finding detail is in `/tmp/hydra-gate-aria-hidden-focusable.log`.
