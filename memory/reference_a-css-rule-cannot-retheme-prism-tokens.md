---
name: a-css-rule-cannot-retheme-prism-tokens
description: "prism-react-renderer writes every code token colour as an inline style, so a .token.comment CSS rule is a silent no-op, and palenight also paints over the kit's own code-block background"
metadata:
  node_type: memory
  type: reference
  originSessionId: 20ca1ae1-6b26-43fa-a10c-3f008cdc3752
  modified: 2026-09-23T08:57:56.610Z
  hub: hub_ui-layer-traps
  visibility: public
---

`/demo/` had a code comment at 2.84:1. I fixed it with a rule in
`site.css`:

```css
.theme-code-block .token.comment { color: var(--c-cobalt-200); }
```

The build was green and the page was unchanged. The rendered markup:

```html
<span class="token comment" style="color:rgb(105, 112, 152);font-style:italic">
```

**prism-react-renderer emits every token colour as an inline style**, from
the theme object. No stylesheet rule reaches it without `!important`.

🔑 **Retheme Prism in the config, not in CSS.** Pass a modified theme
object through `themeConfig.prism`:

```js
const {themes: prismThemes} = require('prism-react-renderer');
const safe = {
  ...prismThemes.palenight,
  styles: prismThemes.palenight.styles.map((s) =>
    s.types.includes('comment') ? {...s, style: {...s.style, color: '#b6c2dd'}} : s),
};
```

`createConfig` in the Conduction preset merges `opts.themeConfig` last, so
a site can override this without a preset change.

## The bigger thing this exposed

`brand.css` sets `--ifm-pre-background: var(--c-cobalt-900)` and
`--ifm-pre-color: var(--c-cobalt-100)`. Palenight paints its own `#292d3e`
over both, so **no Conduction site renders the kit's intended code-block
colour**, and nobody noticed because it still looks like a dark code block.
Sibling of [[a-utility-class-fix-is-a-no-op-where-components-redeclare-it]]:
the declaration is there, something later wins, nothing reports it.

## Also from the same pass

The decidiq WITHDRAWN badge: I set a fixed `--c-cobalt-400` after measuring
only the light panel. In dark the panel flips to cobalt-800 and the badge
read **2.89:1**. A fixed ink over a flipping surface is exactly what
`lint-color-roles.mjs` is built to catch, and it missed this one because
the value is an **inline style in MDX**, which the lint does not parse. See
[[verify-a-colour-against-every-surface-it-lands-on]] and
[[ink-and-surface-must-flip-together-in-dark-mode]].

🔑 Two lint blind spots worth remembering together: the colour-role lint
cannot see inline `style={{}}` in MDX, and the a11y sweep's focus check
samples only `controls.slice(0, 40)` per page (`/academy/` has 179). In
both, "not flagged" is not "passing".

2026-09-23, conduction-website PR #232.
