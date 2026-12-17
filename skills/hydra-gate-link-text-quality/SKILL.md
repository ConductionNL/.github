---
name: hydra-gate-link-text-quality
description: Flag links (`a`, `router-link`, `RouterLink`) whose visible text doesn't describe the destination — "Click here", "Read more", "Learn more", "Here", "More", "Details", and empty link bodies. Screen-reader users tab through a list of links; "Click here / Click here / Click here" is useless. WCAG 2.2 AA SC 2.4.4 (Link Purpose — In Context). Higher false-positive risk than other static gates because context can rescue weak link text — accept `aria-label` and Vue interpolations as escape hatches.
metadata:
  category: Hydra pipeline gate
  tags: [hydra, mechanical-gate, frontend, a11y, wcag]
---

## Hard rule

A link's accessible name must describe its destination. The gate flags:

- **Empty link body** (`<a href="/x"></a>`) — only safe if an `aria-label` is present.
- **Non-descriptive anti-patterns**: `Click here`, `Here`, `Read more`, `Learn more`, `More`, `Continue`, `See more`, `Details`.

Escape hatches:
- `aria-label` / `aria-labelledby` on the link tag — the accessible name comes from the attribute.
- Vue interpolation in the body (`{{ ... }}`) — dynamic; treated as accessible-by-context.

## Fix action

Replace "Click here" / "Read more" with descriptive text:

```vue
<!-- BEFORE -->
For more information, <a href="/help/forms">click here</a>.

<!-- AFTER — link text describes destination -->
Read our <a href="/help/forms">guide to public intake forms</a>.

<!-- ALTERNATIVE: if context truly carries the meaning (article cards, etc.),
     use aria-label to give the link an explicit accessible name -->
<router-link
    :to="{ name: 'article', params: { id: article.id } }"
    :aria-label="t('appid', 'Read article: {title}', { title: article.title })">
  Read more
</router-link>
```

## Related orchestrator gate

`scripts/run-hydra-gates.sh` stage `link-text-quality` runs the same check at gate index 42.

## Verification

- [examples/pass.log](examples/pass.log)
- [examples/fail.log](examples/fail.log)
