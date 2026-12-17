---
name: hydra-gate-prefers-reduced-motion
description: Every `style` block in a `.vue` file that declares `transition:` or `animation:` properties MUST also contain a `@media (prefers-reduced-motion:reduce)` block that disables or shortens the motion. WCAG 2.2 SC 2.3.3 (Animation from Interactions) is Level AAA but a routine Dutch toegankelijkheidsverklaring audit checkpoint — motion sensitivity affects users with vestibular disorders.
metadata:
  category: Hydra pipeline gate
  tags: [hydra, mechanical-gate, frontend, a11y, wcag]
---

## Hard rule

When a `.vue` `<style>` block declares any of:
- `transition:` / `transition-property:` / `transition-duration:` / etc.
- `animation:` / `animation-name:` / `animation-duration:` / etc.

…it MUST also declare a `@media (prefers-reduced-motion: reduce)` block that overrides those properties (typically: `transition: none;` / `animation: none;` for the affected selectors).

## Fix action

```vue
<style scoped>
.btn {
  transition: transform 0.3s ease, box-shadow 0.3s ease;
}
.btn:hover { transform: scale(1.05); }

/* Reduced-motion fallback — preserve hover state, disable the animated transition */
@media (prefers-reduced-motion: reduce) {
  .btn { transition: none; }
}
</style>
```

For full-page animations (loading spinners, success checkmarks, GridStack reorder animations), the override should also stop / shorten the animation:

```css
@media (prefers-reduced-motion: reduce) {
  .spinner { animation-duration: 0.01ms; animation-iteration-count: 1; }
}
```

## Related orchestrator gate

`scripts/run-hydra-gates.sh` stage `prefers-reduced-motion` runs the same check at gate index 45. SC 2.3.3 is AAA so this gate is technically beyond AA compliance — but it's flagged as a routine Dutch audit item, and most agencies (Logius, ACM) include it in their de-facto checklist even when not legally required.

## Verification

- [examples/pass.log](examples/pass.log)
- [examples/fail.log](examples/fail.log)
