---
name: hydra-gate-skip-link
description: Every app entry-point Vue (App.vue, *Root.vue) and admin/settings PHP template must include a skip-to-content affordance — either by wrapping content in `NcContent` (which inherits the NC shell's skip-link) or by including an explicit `a class="skip-link" href="#main"` link. Without it, keyboard users tab through every header / nav item on every page load. WCAG 2.2 AA SC 2.4.1 (Bypass Blocks).
metadata:
  category: Hydra pipeline gate
  tags: [hydra, mechanical-gate, frontend, a11y, wcag]
---

## Hard rule

Every top-level mount root (`src/App.vue`, `src/views/App.vue`, any `*Root.vue` such as `AdminRoot.vue`) and every admin/settings PHP template (`templates/settings/*.php`) MUST satisfy one of:

1. Wrap its content in `<NcContent>` / `<NcAppContent>` / `<NcAppContentList>` — the NC shell ships a working skip-link via these components.
2. Include an explicit skip-link anchor: `<a class="skip-link" href="#main">…</a>` or `<a href="#content">…</a>` as the first focusable element.
3. Carry `id="skip-link"` (or `skip-to-content` / `skip-nav`) on any element that serves as a programmatic-focus target.

Without one of these, the page fails WCAG SC 2.4.1 — keyboard users have no way to bypass repeated navigation blocks (NC's top bar, app nav, breadcrumbs) and must Tab through every link on every page.

## Check

```bash
# Scans src/ root Vue components + templates/settings/*.php for the
# skip-link affordance.
for f in src/App.vue src/views/App.vue $(find src -maxdepth 4 -name '*Root.vue') $(find templates/settings -name '*.php' 2>/dev/null); do
    [ -f "$f" ] || continue
    grep -qE '<NcContent\b|<NcAppContent\b' "$f" && continue
    grep -qE '<a\b[^>]*(class\s*=\s*"[^"]*skip-(link|nav|to-content)|href\s*=\s*"#(main|content|main-content)")' "$f" && continue
    grep -qE 'id\s*=\s*"skip-(link|to-content|nav)"' "$f" && continue
    echo "$f: no <NcContent> shell, no skip-link affordance"
done
```

## Fix action

For each FAIL line:

1. **Preferred: wrap with `<NcContent>`** — the NC shell does the skip-link work for free:
   ```vue
   <template>
     <NcContent app-name="appid">
       <NcAppContent>
         <router-view />
       </NcAppContent>
     </NcContent>
   </template>
   ```
2. **Alternative: add an explicit skip-link** as the first focusable element. Useful for admin/settings templates that don't render through `<NcContent>`:
   ```html
   <a class="skip-link" href="#main">
       <?php p($l->t('Skip to main content')); ?>
   </a>
   <main id="main"><!-- ... --></main>
   ```
   CSS pattern (typically scoped or in a shared stylesheet): `.skip-link { position: absolute; left: -9999px; } .skip-link:focus { left: 0; top: 0; z-index: 9999; }` — visible only when focused.
3. Re-run the check.

## Related orchestrator gate

`scripts/run-hydra-gates.sh` stage `skip-link` runs the same check at gate index 38.

## Verification

- [examples/pass.log](examples/pass.log) — green output
- [examples/fail.log](examples/fail.log) — red output, detail in `/tmp/hydra-gate-skip-link.log`
