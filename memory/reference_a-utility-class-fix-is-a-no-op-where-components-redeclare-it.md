---
name: a-utility-class-fix-is-a-no-op-where-components-redeclare-it
description: "Retargeting a base utility class in brand.css rendered nothing, because eight CSS-module components re-declare the same class at higher specificity"
metadata:
  node_type: memory
  type: reference
  originSessionId: 20ca1ae1-6b26-43fa-a10c-3f008cdc3752
  modified: 2026-09-22T16:45:02.844Z
  hub: hub_ui-layer-traps
  visibility: public
---

I fixed `.cg-yellow` in the preset's `brand.css` to point at a text-safe
citation token, merged it, and released it as `@conduction/docusaurus-preset`
3.50.0. On the surfaces a visitor actually sees, **nothing changed**.

Eight CSS-module components re-declare the same global class at higher
specificity:

```css
/* Hero.module.css */
.title :global(.cg-yellow) { color: var(--c-commonground-yellow); }
```

`.title :global(.cg-yellow)` (0,2,0) beats `.cg-yellow` (0,1,0). The base rule
only won where no component had an opinion, which on this site was nowhere
that mattered. The release was green, the tests passed, and the word stayed
at 1.93:1.

**Why it is the silent-no-op shape.** A version bumped, a package published, a
diff that reads correct in review. Nothing anywhere reports "this declaration
lost". The only instrument that would have caught it is the rendered page, and
I did not look at one before merging.

🔑 **Before changing a global utility class, grep for who else declares it.**
`grep -rn "global(.<class>)" src --include=*.css`. A CSS-module `:global()`
wrapper is invisible to a search for the plain class name in the component,
which is part of why these hid.

## The second half: not every override is wrong

Six of the eight belonged on the themed token. Two were correct as they stood,
and blanket-fixing all eight would have broken them: `CtaBanner` and
`DownloadPanel` paint their own cobalt fill in **both** themes, so their ground
never flips. Measured on the banner cobalt: brand yellow 4.71:1, the
white-ground citation token 1.77:1. On the cobalt-800 panel: 8.14:1 against
3.06:1. This is [[ink-and-surface-must-flip-together-in-dark-mode]] seen from
the other side, and [[verify-a-colour-against-every-surface-it-lands-on]].

**The discriminator was already in the file.** Every one of these components
also declares a Nextcloud-blue citation beside the yellow one. The two with a
fixed dark ground had already switched it to the lighter
`--c-nextcloud-cyan`; the six theme-aware ones kept `--c-nextcloud-blue`. The
codebase had answered the question years before I asked it. Look for an
existing sibling decision before inventing a rule.

Shipped as design-system PRs #86 (the incomplete fix, 3.50.0) and #87 (the
real one, 3.50.1), 2026-09-22.
