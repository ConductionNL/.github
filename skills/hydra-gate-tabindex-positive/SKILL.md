---
name: hydra-gate-tabindex-positive
description: Detect any `tabindex="N"` where N ≥ 1 in `.vue` / `.js` / `.ts` files under `src/`. Positive tabindex values pull the element out of natural document order and into a parallel "tab sequence" that almost never matches user expectations — WCAG 2.2 AA SC 2.4.3 (Focus Order). The only correct values are `tabindex="0"` (in natural order) or `tabindex="-1"` (programmatically focusable, not in tab order).
metadata:
  category: Hydra pipeline gate
  tags: [hydra, mechanical-gate, frontend, a11y, wcag]
---

## Hard rule

`tabindex` may only be set to:

- `"0"` — element joins the natural tab order at its document position.
- `"-1"` — element is programmatically focusable (via JS / `.focus()`) but not reachable by Tab.

**Never** `tabindex="1"`, `tabindex="2"`, …, `tabindex="999"`. Positive values create a parallel tab sequence that runs before the natural order — every other element on the page is silently demoted. Maintaining a meaningful positive-tabindex sequence across a real component tree is intractable, and the bug always shows up as "Tab skips half the form" weeks after the fact.

## Purpose

WCAG 2.2 AA SC 2.4.3 (Focus Order) requires focus order to "preserve meaning and operability." The natural DOM order is the only sustainable way to do this in a Vue + Pinia component tree. Positive tabindex values violate the SC the moment any sibling component is added, removed, or reordered.

This is a hard, mechanical rule — there's no judgment call. Any positive value is wrong. The gate catches it before reviewer time is wasted explaining the WHATWG spec for the Nth time.

## Check

```bash
# Scans .vue / .js / .ts files under src/ for any tabindex="N" where N ≥ 1.
# Quoted-value form only — `:tabindex="someComputed"` is reviewer-judgment
# because the runtime value could be anything.
grep -rnE 'tabindex[[:space:]]*=[[:space:]]*"[[:space:]]*[1-9][0-9]*[[:space:]]*"' src/ \
    --include='*.vue' --include='*.js' --include='*.ts'
```

The regex `[1-9][0-9]*` matches any positive integer (1, 2, …, 99, …). It does NOT match `0` or `-1` (which is `-` followed by `1`, the `-` is outside the character class).

## Fix action

For each FAIL line:

1. **Change to `tabindex="0"`** if the element should be reachable by Tab in natural order:
   ```vue
   <!-- BEFORE -->
   <div role="button" tabindex="3" @click="open">Custom button</div>

   <!-- AFTER -->
   <div role="button" tabindex="0" @click="open" @keydown.enter="open">Custom button</div>
   ```
2. **Change to `tabindex="-1"`** if the element should be programmatically focusable only (e.g. modal containers that JS calls `.focus()` on at mount but shouldn't pollute the tab order):
   ```vue
   <div class="modal-content" tabindex="-1" ref="modalRoot">…</div>
   ```
3. **Remove `tabindex` entirely** if the element is already a natively-focusable HTML element (`<button>`, `<a href>`, `<input>`, `<select>`, `<textarea>`, `[contenteditable]`). Those are in the tab order by default — adding `tabindex` is pure noise.
4. **Refactor for natural order** if the original positive value was an attempt to reorder Tab traversal. Almost always the fix is to reorder the DOM, not to fight the browser with tabindex values.
5. Re-run the check.

## Related orchestrator gate

`scripts/run-hydra-gates.sh` stage `tabindex-positive` runs the same check at gate index 36. The axe-core ruleset also flags positive tabindex values (rule id `tabindex`), so gate 33 (axe-core) catches anything this gate misses (e.g. dynamic bound expressions evaluating to positive ints at render time).

## Verification

Sample gate output is in [examples/](examples/):
- [examples/pass.log](examples/pass.log) — what stdout looks like when this gate is green on the diff
- [examples/fail.log](examples/fail.log) — what stdout looks like when this gate finds a violation; per-finding detail is in `/tmp/hydra-gate-tabindex-positive.log`.
