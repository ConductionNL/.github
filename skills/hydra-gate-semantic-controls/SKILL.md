---
name: hydra-gate-semantic-controls
description: Detect non-semantic block/inline elements (`div`, `span`, `a` without `href`, `li`, `p`, etc.) in `.vue` templates that carry an `@click` / `v-on:click` handler but lack the trio of `role="button"` + `tabindex` + a key handler (`@keydown` / `@keyup` / `@keypress`). Without all three, the control is mouse-only — fails WCAG 2.2 AA SC 2.1.1 (Keyboard) and 4.1.2 (Name, Role, Value). The right fix is almost always to use `NcButton` / `button` / an `a` with `href` instead — they ship native keyboard support.
metadata:
  category: Hydra pipeline gate
  tags: [hydra, mechanical-gate, frontend, a11y, wcag]
---

## Hard rule

If a Vue template attaches a `@click` handler to a non-interactive HTML element (`<div>`, `<span>`, `<p>`, `<li>`, `<header>`, etc.), that element MUST also declare:

1. An interactive `role` attribute (typically `role="button"`),
2. A `tabindex` (typically `tabindex="0"`), AND
3. A keyboard activation handler (`@keydown.enter`, `@keydown.space`, or equivalent).

Without all three, the control is reachable and operable by a mouse user but invisible to keyboard users and screen readers. This fails **WCAG 2.2 AA Success Criterion 2.1.1 (Keyboard)** — all functionality must be operable via keyboard — and **4.1.2 (Name, Role, Value)** — assistive tech needs to know the element is an interactive control.

The right fix is almost always to **use a real interactive element**: `<NcButton>`, `<button>`, or `<a href="...">`. Real interactive elements:

- Are in the tab order by default (no `tabindex` needed).
- Activate on Enter / Space by default (no key handler needed).
- Expose the correct role to AT by default (no `role=` needed).

The role/tabindex/keydown trio is the fallback for cases where structural reasons force a non-semantic wrapper. It is rarely the right answer.

## Purpose

The `<div @click>` antipattern is the second-most-cited a11y violation in axe-core data across the European-government surface, after missing alt text. It looks fine in development (the mouse path works), but:

1. **Keyboard users** (motor-impaired users, power users navigating by Tab) cannot reach the control.
2. **Screen-reader users** see "div, click event handler attached" — no role, no name. The control is announced as "blank" or skipped.
3. **Voice-control users** ("Click the Save button") cannot trigger the action because there is no role=button to bind the voice command to.

Catching this statically at PR time is cheaper than catching it post-deploy when an accessibility audit fails Status A → B.

## Check

```bash
# Run from the app's repo root.
# Scans every non-semantic element with @click and reports each one missing
# role= or tabindex= or a keyboard handler.
find src -name '*.vue' 2>/dev/null | while IFS= read -r vue; do
    flat=$(tr '\n' ' ' < "${vue}")
    echo "${flat}" \
        | grep -oE '<(div|span|a|p|li|article|section|header|footer|aside|main|nav)\b[^>]*(@click|v-on:click)[^>]*>' \
        | while IFS= read -r tag; do
            # Real anchor with href = native keyboard-accessible; skip.
            if echo "${tag}" | grep -qE '^<a\b[^>]*\bhref='; then continue; fi
            has_role=0; has_ti=0; has_kh=0
            echo "${tag}" | grep -qE '(^|[[:space:]])(:?role|v-bind:role)=' && has_role=1
            echo "${tag}" | grep -qE '(^|[[:space:]])(:?tabindex|v-bind:tabindex)=' && has_ti=1
            echo "${tag}" | grep -qE '(@keydown|@keyup|@keypress|v-on:keydown|v-on:keyup|v-on:keypress)' && has_kh=1
            if [ "${has_role}" -eq 0 ] || [ "${has_ti}" -eq 0 ] || [ "${has_kh}" -eq 0 ]; then
                echo "${vue}: ${tag}"
            fi
        done
done
```

## Fix action

For each FAIL line:

1. **Default fix — replace with a real interactive element.** This is almost always the right move:
   ```vue
   <!-- BEFORE -->
   <div class="card" @click="openDetail">
     <h3>{{ title }}</h3>
     <p>{{ summary }}</p>
   </div>

   <!-- AFTER (preferred) -->
   <NcButton type="tertiary-no-background" @click="openDetail" :aria-label="t('appid', 'Open {title}', { title })">
     <template #default>
       <div class="card-content">
         <h3>{{ title }}</h3>
         <p>{{ summary }}</p>
       </div>
     </template>
   </NcButton>
   ```
2. **Navigation card → `<router-link>`** (renders as `<a href>`, native keyboard-accessible):
   ```vue
   <router-link :to="{ name: 'EntityDetail', params: { id } }" class="card">
     <h3>{{ title }}</h3>
   </router-link>
   ```
3. **External link → `<a href>`** with `rel="noopener noreferrer"`:
   ```vue
   <a :href="externalUrl" target="_blank" rel="noopener noreferrer">…</a>
   ```
4. **Fallback — keep the wrapper, add the trio.** Only when structural reasons force it (e.g. an entire row of a table is clickable AND keyboard-activatable AND screen-reader-named):
   ```vue
   <div
       class="row"
       role="button"
       tabindex="0"
       :aria-label="t('appid', 'Open row {n}', { n: row.id })"
       @click="openRow(row)"
       @keydown.enter="openRow(row)"
       @keydown.space.prevent="openRow(row)">
     …
   </div>
   ```
5. Re-run the check.

### Common false-positive shapes to know

- **`<NcButton>` / `<NcActionButton>` / `<NcListItem>`** — these are Vue component invocations, not literal HTML tags, so the gate doesn't fire. Those components handle keyboard activation internally per their published contract.
- **`<a href="...">` with `@click`** — real anchors with `href` are excluded because they're already keyboard-accessible. The `@click` is treated as additive (modifier handling, etc.).
- **Vue 3 `@click.exact` / `@click.stop`** — the regex matches the attribute name `@click`, not its modifiers, so it still fires when the modifier-decorated handler is on a non-semantic element. That's intentional — the keyboard problem is the same regardless of click modifiers.

## Related orchestrator gate

`scripts/run-hydra-gates.sh` stage `semantic-controls` runs the same check at gate index 19. [ADR-010](../../openspec/architecture/adr-010-nl-design.md) declares WCAG 2.2 AA as the target; [openspec/architecture/wcag-coverage.md](../../openspec/architecture/wcag-coverage.md) maps SC 2.1.1 and SC 4.1.2 to this gate.

## Verification

Sample gate output is in [examples/](examples/):
- [examples/pass.log](examples/pass.log) — what stdout looks like when this gate is green on the diff
- [examples/fail.log](examples/fail.log) — what stdout looks like when this gate finds a violation; per-finding detail is in `/tmp/hydra-gate-semantic-controls.log` so the builder/reviewer can read line-by-line and apply Fix actions deterministically. Confirm the gate is green by running `./scripts/run-hydra-gates.sh --scope-to-diff` from the app dir before pushing.
