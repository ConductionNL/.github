---
name: verify-executing-code-not-the-deployed-bundle
description: "A correct deploy + a 'fresh' browser session can still execute the OLD bundle — prove which code is running by reading $options.methods.X.toString() BEFORE clicking anything destructive"
metadata:
  node_type: memory
  type: reference
  originSessionId: bed7efe5-00c3-4604-b0a3-a5f34c05c853
  hub: hub_ci-stale-world
  visibility: public
---

Grepping the **served** file proves the deploy landed. It does **not** prove the browser is *executing* it. On 2026-07-12 I deployed the CnEditDataModal schema-delete fix, verified the served `openbuild-main.js` contained it, opened the app in "fresh" browser-2 — and the UI ran the **old** code. Clicking Remove then re-triggered the very unlink-before-delete corruption I had just fixed (register 2466 went `[4432,4434]` → `[4432]` again; had to repair by hand a second time).

Why the "fresh session" lied: the [[browser-pool-shares-one-chrome]] pool shares ONE Chrome profile, so browser-2 inherited the HTTP cache of whatever tab had already loaded openbuild. Combined with [[openbuild-deploy-path-and-cachebust]] (`Cache-Control: max-age=15778463`, **no `?v=`** on `openbuild-main.js`/`openbuild-builder.js`), the stale bundle is served from cache indefinitely. Note the *async chunks* DO carry `?v=<hash>` and bust correctly — so a page can run a mix of new chunks and a stale entry bundle, which is even more confusing.

**Prove which code is executing** (Vue 2 — works through teleported dialogs, where `el.__vue__` on the dialog node is null):

```js
const roots = [];
document.querySelectorAll('*').forEach(e => { if (e.__vue__ && !roots.includes(e.__vue__.$root)) roots.push(e.__vue__.$root) })
let found = null
const walk = (vm) => { if (found || !vm) return
  if (vm.$options?.methods?.removeSchema) { found = vm; return }   // <- a method only the NEW code has
  (vm.$children || []).forEach(walk) }
roots.forEach(walk)
found.$options.methods.removeSchema.toString()      // read the ACTUAL running source
found.$options.computed.cascadeWarning.toString()   // computeds too
```

Minified source still reads fine, and the minifier's rewrites are recognisable: `if (code === 'x' && !flag)` compiles to `"x"!==i||t)` (inverted, else-branch first) — don't mistake that for a missing guard.

**Rule: before any click that can destroy data, assert on the executing source, not on the deployed file.** A stale bundle turns a live-verify into both a false negative *and* a repeat of the original data loss.

Cache-bust that works (from the loaded page): `for (const s of scripts) await fetch(s, {cache:'reload'})` → unregister service workers → navigate `about:blank` → navigate back. See [[dev-instance-unversioned-js-stale-bundle]].

Related: [[test-through-ui-not-api]] — testing through the UI is right, but the UI will happily run code from six months ago.
