---
name: mdx-block-jsx-and-autolink-break-hydration
description: "Two MDX constructs silently break React hydration on a green Docusaurus build — a block-level JSX tag whose children span lines, and a bare email/URL inside an <a>"
metadata:
  node_type: memory
  type: reference
  originSessionId: 3013ccf0-4be7-4736-be12-48a4ca04d622
  modified: 2026-08-06T05:56:20.007Z
  hub: hub_build-deps-e2e
  visibility: public
---

Two MDX constructs turn valid-looking source into **invalid HTML**, which
the browser's parser repairs differently from React's client tree, so the
page fails hydration (React **#418**, sometimes **#423**). Hit **seven
times** on conduction-website across 2026-08-05/06.

**1. A block-level JSX tag whose children span multiple lines.** MDX parses
those children as markdown and wraps them in a paragraph of its own:

```jsx
<p style={{margin: 0}}>
  Lauriergracht 14h<br/>
  1016 RR Amsterdam
</p>
```

ships as `<p style><p>Lauriergracht…</p></p>`, which the parser splits into
three siblings — the authored `<p style>` renders **empty** with the text
beside it. Server: 5 children. React: 3.

Same for `<blockquote>` wrapping a `<p>`, and any `<div>` whose children are
prose on their own lines.

**2. A bare email address or URL inside an `<a>`.** MDX auto-links it,
nesting `<a>` in `<a>`:

```jsx
<a href="mailto:info@conduction.nl">info@conduction.nl</a>   <!-- nested <a> -->
<a href="mailto:info@conduction.nl">{'info@conduction.nl'}</a> <!-- fine -->
```

**Fixes:** keep the element's children on ONE line; pass literal text as a
JSX string `{'…'}`; or define the whole block as `export const X = (…)`
above the content, where JSX is never re-parsed.

🔑🔥 **None of this is visible.** The build is green, the page renders
correctly, screenshots look perfect. Only the console says anything, so the
only instrument that finds it is an assertion on console errors across every
route. That is why conduction-website's `e2e/smoke.spec.js` visits all 28
routes and asserts zero console errors — it found five broken pages the
first time it ran.

**To locate the offending node**, diff the SSR HTML against the hydrated DOM
rather than reading MDX hoping to spot it:

```js
const res = await fetch(location.pathname, {cache: 'no-store'});
const ssr = new DOMParser().parseFromString(await res.text(), 'text/html');
// walk both trees in parallel; report the first differing child count
```

It reports e.g. `liveKids: "H3,P,P"` vs `ssrKids: "H3,P,P,P,P"`, and the
node's text tells you which source block to fix.

⚠️ A `<div>` appearing next to a `<pre>` only on the client is Docusaurus's
own code-block affordance, not a bug — the walker reports the first
difference, which is not always the cause.

Related: [[docusaurus-stale-cache-manufactures-a-phantom-bug]] —
verify the fix is actually in the bundle before believing the browser.

Oct 2026, nextcloud-vue docs (run `npm run check:docs-mdx`, it compiles all ~1050 generated pages; check:docs and check:jsdoc do not catch these): a bare `<app>` or `<App>` in a doc page, a `|` between two code shapes inside a table-cell code span (splits the cell and leaves a bare `{`), and a raw "Absent until <date>" all broke the MDX compile. Fix: put each shape in its own code span, write `{app}` in a code span, wrap placeholders in code. The pre-commit hook cannot regenerate reference pages without docusaurus dependencies installed; lanes borrowed another clone's docusaurus/node_modules by symlink for generation and removed it afterwards.
