---
name: nginx-add-header-replaces-inherited
description: An add_header in a nested nginx location DISCARDS every inherited add_header — security headers vanish from exactly the JS/CSS responses; plus an uncached index.html ships stale SPA bundles forever
metadata:
  node_type: memory
  type: reference
  originSessionId: 3b741a08-1cd4-4bd4-95d4-c49a3a48f35e
  modified: 2026-08-14T16:50:39.965Z
  hub: ops-incidents
  visibility: public
---

Found 2026-08-14 in `tilburg-woo-ui/config/nginx.conf.template`. Both bugs were
invisible from the config — only a `curl -I` on each content type showed them.

## 1. `add_header` does not merge, it REPLACES

Server block had the security headers; a nested `location ~* \.(js|css|...)$`
block set `add_header Cache-Control`. That single add_header **discarded every
inherited one**:

```
$ curl -sI /            → X-Content-Type-Options, X-Frame-Options, X-XSS-Protection ✅
$ curl -sI /static/x.js → NONE of them ❌   ← executable content, the one place nosniff matters
```

🔑 The headers were present on the file everyone eyeballs (index.html) and
absent on every file that actually carries code. **Check headers per content
type, not once on `/`.** Fix: repeat the security headers in every location
block that sets any add_header of its own.

## 2. `expires` + `add_header Cache-Control` = TWO contradictory headers

```
Cache-Control: max-age=3600      ← from `expires 1h`
Cache-Control: public, immutable ← from add_header
```
Set Cache-Control **once, by hand**; don't pair `expires` with an add_header.

## 3. An uncached `index.html` makes every deploy ship stale bundles

`index.html` fell through to `location /` with **no Cache-Control at all**, so
browsers applied *heuristic* freshness. It is the only file naming the
content-hashed chunks, so returning visitors keep requesting chunk filenames
that no longer exist. This is what bit me mid-verification: the image contained
my fix, the container served it, and the browser still rendered the old DOM —
I nearly concluded the code change was wrong.

✅ `index.html` → `no-cache, must-revalidate`; `/static/` (hashed) →
`max-age=31536000, immutable`; unhashed root assets → short + `must-revalidate`.

🔑 **Before concluding a code change didn't work, prove which bytes the browser
ran.** `grep -rl '<marker>'` inside the container beat guessing; the image was
correct all along. Related: [[api-green-is-not-ui-green]].

## Bonus instrument trap (same session)

Reading DOM nodes captured *before* a React re-render reports the **detached**
old nodes. I grabbed `[...thead tr > *]`, clicked sort, then read `aria-sort`
off that array — empty, so I "found" the attribute missing. It was there; the
row order had changed too. **Re-query the DOM after the interaction**, never
reuse a node list across a state change.
