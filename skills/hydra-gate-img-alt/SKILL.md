---
name: hydra-gate-img-alt
description: Detect `img` tags in `.vue` files that ship without an `alt` / `:alt` / `v-bind:alt` / `alt-text` attribute. Per WCAG 2.2 AA SC 1.1.1 (Non-text Content), every image needs a text alternative — decorative images get `alt=""`. Without the attribute, screen readers fall back to announcing the filename or skip the image entirely. Mechanically catches the SC 1.1.1 baseline that axe-core only sees once the DOM renders.
metadata:
  category: Hydra pipeline gate
  tags: [hydra, mechanical-gate, frontend, a11y, wcag]
---

## Hard rule

Every `<img>` element in a Vue template MUST declare a text alternative — either a literal `alt="..."` for content images, `alt=""` for purely decorative images, or a bound `:alt="..."` / `v-bind:alt="..."` / `alt-text="..."` when the value comes from a prop or computed property.

This is the WCAG 2.2 AA Success Criterion **1.1.1 Non-text Content** baseline — the single most-cited a11y violation by axe-core across the European-government surface. The gate enforces it statically at PR time so the violation never reaches a browser-based scan.

## Purpose

`<img>` without `alt` produces three observable failures:

1. **Screen readers (NVDA, VoiceOver, JAWS)** announce the image's `src` filename ("decoration-icon-v3.svg") or skip silently — both useless.
2. **Browser image-loading failures** show no text fallback, so a user on a low-bandwidth or proxied connection sees a broken-image icon with no context.
3. **axe-core, Lighthouse, Pa11y** all report this as serious/critical — gating it pre-merge avoids the iteration cost of finding it post-deploy.

Decorative images (icons paired with a visible label, ornamental backgrounds rendered as `<img>`) still need `alt=""` — the empty string tells assistive tech to skip the image. Omitting `alt` entirely is never correct.

## Check

```bash
# Run from the app's repo root. Scans every <img> opening tag (multi-line
# attribute lists are flattened) and reports each one missing alt /:alt
# /v-bind:alt /alt-text.
find src -name '*.vue' 2>/dev/null | while IFS= read -r vue; do
    flat=$(tr '\n' ' ' < "${vue}")
    echo "${flat}" \
        | grep -oE '<img\b[^>]*>' \
        | while IFS= read -r tag; do
            if ! echo "${tag}" | grep -qE '(^|[[:space:]])(:?alt|v-bind:alt|alt-text)='; then
                echo "${vue}: ${tag}"
            fi
        done
done
```

## Fix action

For each FAIL line:

1. **Content image** (logos, screenshots, user avatars, illustrations that convey meaning) — add a descriptive `alt` translated via `t()`:
   ```vue
   <img
       :src="user.avatar"
       :alt="t('appid', 'Avatar of {name}', { name: user.displayName })"
       class="user-avatar" />
   ```
2. **Decorative image** (visual flourish next to a labelled control, ornament paired with a text label) — use empty alt:
   ```vue
   <img src="img/decoration.svg" alt="" aria-hidden="true" class="ornament" />
   ```
3. **Icons** — prefer `vue-material-design-icons` (`<HomeIcon :size="24" />`) over `<img>`. Icon components render `<svg>` with a proper `<title>` element when given `:title`, and inherit `aria-hidden` when used alongside text.
4. **Status / decorative SVGs already inline** — these are not `<img>` tags so the gate doesn't fire. If a non-decorative inline `<svg>` needs a label, use `aria-labelledby` pointing at a `<title>` element inside the SVG.
5. Re-run the check.

### Common false-positive shapes to know

- `<img v-if="...">` short-circuited templates — the gate's regex only sees the literal tag, so the rule still applies. Add `alt` (or `:alt`) on the tag itself.
- Dynamic `<img :src="...">` with no alt — even if `src` is a prop, you still need a bound `:alt` or `alt=""`. Bound `:src` ≠ exemption.
- `<NcAvatarMenu>` / `<NcUserBubble>` / other component wrappers — these are component invocations, not literal `<img>` tags, so the gate doesn't fire. Those components handle their own a11y.

## Related orchestrator gate

`scripts/run-hydra-gates.sh` stage `img-alt` runs the same check at gate index 18. [ADR-010](../../openspec/architecture/adr-010-nl-design.md) declares WCAG 2.2 AA as the target; [openspec/architecture/wcag-coverage.md](../../openspec/architecture/wcag-coverage.md) maps SC 1.1.1 to this gate.

## Verification

Sample gate output is in [examples/](examples/):
- [examples/pass.log](examples/pass.log) — what stdout looks like when this gate is green on the diff
- [examples/fail.log](examples/fail.log) — what stdout looks like when this gate finds a violation; per-finding detail is in `/tmp/hydra-gate-img-alt.log` so the builder/reviewer can read line-by-line and apply Fix actions deterministically. Confirm the gate is green by running `./scripts/run-hydra-gates.sh --scope-to-diff` from the app dir before pushing.
