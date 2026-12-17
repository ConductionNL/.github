---
name: style-loader-inlines-a-stylesheet-into-an-always-loaded-script
description: "An `import '...css'` under style-loader does not emit a stylesheet, it inlines the CSS into the JS bundle as a string; 80.9% of hermiq's every-page companion script was one CSS file."
metadata:
  node_type: memory
  type: reference
  originSessionId: cca4decf-4691-4f3d-b405-8aa0e0c27b06
  modified: 2026-09-06T09:39:55.953Z
  hub: hub_patterns-ci-gates-and-tooling
  visibility: public
---

`src/companion.js` did `import '@conduction/nextcloud-vue/dist/nextcloud-vue.css'`.
The fleet webpack config uses `style-loader` (`use: ['style-loader','css-loader','sass-loader']`),
which **does not emit a `.css` file**: it inlines the stylesheet into the JS bundle as a
string literal that injects a `<style>` at runtime.

That bundle is attached with `\OCP\Util::addInitScript`, so **every page of the whole
Nextcloud instance** fetched it. It weighed 2 MB.

**🔑 ATTRIBUTE THE BUNDLE WITH ITS OWN SOURCE MAP.** Guessing was wrong twice; the map
is exact. `js/<name>.js.map` has `sources` + `sourcesContent`:

```js
const m=JSON.parse(fs.readFileSync('js/hermiq-companion.js.map','utf8'))
m.sources.forEach((s,i)=>{ /* group by node_modules/<pkg>, sum sourcesContent[i].length */ })
```

Result, measured 2026-09-06:

```
1861 KB  80.9%  @conduction/nextcloud-vue/dist/nextcloud-vue.css   <- ONE css file
 271 KB  11.8%  @vue/runtime-core
  11 KB   0.5%  the app's own source
```

⚠️ A crude `grep -o '\.\w[\w-]*{'` over the bundle found only 6.7 KB of "css-looking"
text and I nearly concluded the CSS was not the problem. Minified CSS inside a JS string
literal does not match naive selector patterns. **The map, not a regex.**

**The fix**: emit it as a real file (a small `scripts/build-*-css.js` copy step wired
into `npm run build`, `css/` gitignored like `js/`) and request it with a `<link>` from
inside the mount function, **after the mount guards pass**. Then a page that gets no
widget fetches nothing.

Measured after: eager JS 356.4 KB → **32.6 KB** gz; a page with no companion went from
~531 KB to 33 KB and no stylesheet.

**Count the CSS in the budget check anyway.** Measuring only the JS would have reported a
323 KB saving when 142 KB of it merely moved to a file the browser still fetches. The
real wins are caching and parse cost, plus the pages that now fetch none of it.

**⚠️ SWEPT THE FLEET, and it does NOT generalise.** decidesk and openregister also import
the library CSS, but in `src/main.js`, which is the app's OWN page bundle and loads only
on that app's pages. Only hermiq had the import on an `addInitScript` entry, which is
what made it every-page. The test is not "does it import the CSS" but **"is the importing
entry attached with `addInitScript`"**.

See [[a-css-url-under-apps-appid-returns-the-spa-shell]] for the URL trap in the fix, and
[[a-check-not-listed-in-frontend-checks-runs-nowhere]] for why it was 33% over unnoticed.
