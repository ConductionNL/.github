---
name: hydra-gate-img-alt-empty-only
description: Detect an `img` carrying `alt=""` (literal empty alt — "explicitly decorative") paired with a `:src` / `v-bind:src` whose bound expression contains a semantic noun (`avatar`, `photo`, `thumbnail`, `picture`, `headshot`, `portrait`, `profilePicture`). These are content images by name — silencing `hydra-gate-img-alt` with `alt=""` is the "I made the gate green by lying" anti-pattern. WCAG 2.2 AA SC 1.1.1.
metadata:
  category: Hydra pipeline gate
  tags: [hydra, mechanical-gate, frontend, a11y, wcag]
---

## Hard rule

If an `<img>` tag has:

1. A literal `alt=""` (empty), AND
2. A bound `:src="..."` / `v-bind:src="..."` whose expression body contains one of the semantic content-image nouns: `avatar`, `photo`, `thumbnail`, `picture`, `headshot`, `portrait`, `profilePicture`,

then the developer has silenced gate 31 (`img-alt`) without providing a real text alternative. Empty alt means "decorative" — but a dynamically-bound `:src="user.avatar"` is by definition not decorative; it represents content the user can see and a screen-reader user can't.

The gate fires only on these narrow shapes to keep false-positive risk low. Static decorative images (`<img src="img/decoration.svg" alt="">`) and explicitly-bound decorative expressions (`<img :src="ornamentUrl" alt="">`) still pass.

## Purpose

Gate 31 (`hydra-gate-img-alt`) requires every `<img>` to declare an `alt` attribute. The legitimate ways to satisfy it:

- `alt="..."` with descriptive text (content image)
- `:alt="t(...)"` with bound text (computed content image)
- `alt=""` (decorative — screen readers skip)

The anti-pattern: developer hits gate 31 on `<img :src="user.avatar" />`, adds `alt=""` to "fix" it, and ships an avatar that's invisible to screen-reader users. This gate is gate 31's escalation: it catches the most common high-signal shape of the lie.

The semantic noun list (`avatar`, `photo`, `thumbnail`, `picture`, `headshot`, `portrait`, `profilePicture`) is deliberately narrow. These are nouns that almost never describe decorative images in Conduction's app fleet. Words like `icon` or `image` are too ambiguous to gate (an `icon` can be either content or decoration) and are left to reviewer judgment.

## Check

```bash
# Scans .vue files for the offending pattern.
find src -name '*.vue' 2>/dev/null | while IFS= read -r vue; do
    flat=$(tr '\n' ' ' < "${vue}")
    echo "${flat}" \
        | grep -oE '<img\b[^>]*>' \
        | while IFS= read -r tag; do
            echo "${tag}" | grep -qE 'alt\s*=\s*"\s*"' || continue
            src_expr=$(echo "${tag}" | grep -oE '(:src|v-bind:src)\s*=\s*"[^"]*"' | head -1)
            [ -z "${src_expr}" ] && continue
            if echo "${src_expr}" | grep -qiE '\b(avatar|photo|thumbnail|picture|headshot|portrait|profilePicture)\b'; then
                echo "${vue}: ${tag}"
            fi
        done
done
```

## Fix action

For each FAIL line:

1. **Provide a real bound alt** — describe the dynamic content:
   ```vue
   <!-- BEFORE — empty alt lies about a content image -->
   <img :src="user.avatar" alt="" class="avatar" />

   <!-- AFTER — descriptive bound alt -->
   <img
       :src="user.avatar"
       :alt="t('appid', 'Avatar of {name}', { name: user.displayName })"
       class="avatar" />
   ```
2. **Prefer the NC avatar component** when the image really is a user avatar — it handles fallback initials, sizing, and the alt internally:
   ```vue
   <NcAvatar :user="user.uid" :display-name="user.displayName" :size="32" />
   ```
3. **If the image truly IS decorative** (and the semantic noun in the src is misleading — rare), rename the prop / variable to remove the noun so the gate stops firing. The gate is signalling that your code reads ambiguously; renaming clarifies intent.
4. Re-run the check.

### Suppressing a false positive

If you genuinely have a decorative image whose computed src happens to contain one of the semantic nouns (e.g. a hash-based prop that includes "thumbnail" in the URL path but renders a pure ornament), the right move is to rename the prop. There is no per-tag suppression because the cost of a real false-negative (a content avatar with empty alt) is high — silently broken accessibility — and the cost of renaming a confusingly-named prop is low.

## Related orchestrator gate

`scripts/run-hydra-gates.sh` stage `img-alt-empty-only` runs the same check at gate index 35. Pairs with gate 31 (`hydra-gate-img-alt`) — gate 31 catches missing alt, gate 35 catches false-decorative alt. Together they enforce WCAG 2.2 AA SC 1.1.1 (Non-text Content) for dynamic content images.

## Verification

Sample gate output is in [examples/](examples/):
- [examples/pass.log](examples/pass.log) — what stdout looks like when this gate is green on the diff
- [examples/fail.log](examples/fail.log) — what stdout looks like when this gate finds a violation; per-finding detail is in `/tmp/hydra-gate-img-alt-empty-only.log`.
