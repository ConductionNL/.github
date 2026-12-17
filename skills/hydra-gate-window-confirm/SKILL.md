---
name: hydra-gate-window-confirm
description: Detect literal `window.confirm(` / `window.alert(` / `window.prompt(` calls in `.vue` / `.js` / `.ts` files under `src/`. ADR-004 hard rule — native browser dialogs break Nextcloud theming, ignore the NL Design System token set, and don't expose a queryable role to assistive tech that matches the surrounding NC shell (WCAG 2.2 SC 4.1.2). Use `NcDialog` (informational/confirm) or `CnFormDialog` (form-bearing) instead. Diff-scoped so inherited debt in unchanged files is ignored.
metadata:
  category: Hydra pipeline gate
  tags: [hydra, mechanical-gate, frontend, a11y, wcag]
---

## Hard rule

Frontend code MUST NOT call `window.confirm(...)`, `window.alert(...)`, or `window.prompt(...)`. These are forbidden by ADR-004 for three reasons:

1. **Theming break** — native dialogs ignore Nextcloud's CSS variables and the NL Design System token set, so they look out of place on every NC theme (Rijkshuisstijl, Utrecht gemeente, dark mode, …).
2. **WCAG 2.2 SC 4.1.2 (Name, Role, Value)** — native dialogs don't expose ARIA roles in a way that integrates with the rest of the NC shell. Screen-reader users get a context switch with no announcement coherent with the app surrounding it.
3. **WCAG 2.2 SC 3.3.4 (Error Prevention)** — for destructive/legal/financial actions, the native confirm is OK for keyboard-activate but lacks the structured "review, undo, confirm" affordances that `CnDeleteDialog` or `NcDialog` ship by default.

The right replacement is almost always:

- `NcDialog` — yes/no/info confirms.
- `CnFormDialog` — confirms that need a form input.
- `CnDeleteDialog` — destructive-action confirms with named-resource preview.

## Purpose

The hard rule has been in ADR-004 since the project started but had no mechanical enforcement — reviewers caught it inconsistently, especially in older code paths that were renovated piecemeal. This gate closes that gap with a regex check that runs on every PR.

## Check

```bash
# Scans .vue / .js / .ts files under src/ for the three forbidden calls.
grep -rnE '\bwindow\.(confirm|alert|prompt)\s*\(' src/ \
    --include='*.vue' --include='*.js' --include='*.ts'
```

The `\b` word-boundary prefix prevents matches inside identifier names like `myWindowConfirmCallback` or `WindowConfirmEvent`.

## Fix action

For each FAIL line:

1. **Confirm dialog** (yes/no decision):
   ```vue
   <!-- BEFORE -->
   if (window.confirm(t('appid', 'Delete this object?'))) {
     this.deleteObject()
   }

   <!-- AFTER -->
   <NcDialog
       v-if="showDeleteConfirm"
       :name="t('appid', 'Delete object')"
       :message="t('appid', 'This will permanently delete the object. Continue?')"
       :buttons="[
         { label: t('appid', 'Cancel'), callback: () => showDeleteConfirm = false },
         { label: t('appid', 'Delete'), type: 'error', callback: deleteObject },
       ]" />
   ```
2. **Alert** (informational notification — usually a misplaced toast):
   ```javascript
   // BEFORE
   window.alert(t('appid', 'Saved successfully'))

   // AFTER — use the global toast system
   import { showSuccess } from '@nextcloud/dialogs'
   showSuccess(t('appid', 'Saved successfully'))
   ```
3. **Prompt** (text input — almost always wants a form dialog):
   ```javascript
   // BEFORE
   const name = window.prompt(t('appid', 'Enter a name'))

   // AFTER — use CnFormDialog with a single field schema
   ```
4. **Destructive-action confirm** — prefer `CnDeleteDialog` which encodes the WCAG SC 3.3.4 pattern (named-resource preview + double-confirm for high-impact items).
5. Re-run the check.

## Related orchestrator gate

`scripts/run-hydra-gates.sh` stage `window-confirm` runs the same check at gate index 21. [ADR-004](../../openspec/architecture/adr-004-frontend.md) line 14 declares this as a hard rule.

## Verification

Sample gate output is in [examples/](examples/):
- [examples/pass.log](examples/pass.log) — what stdout looks like when this gate is green on the diff
- [examples/fail.log](examples/fail.log) — what stdout looks like when this gate finds a violation; per-finding detail is in `/tmp/hydra-gate-window-confirm.log`.
