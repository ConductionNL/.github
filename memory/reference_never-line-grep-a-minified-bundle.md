---
name: never-line-grep-a-minified-bundle
description: "grep -c on a minified bundle is meaningless (one line) and matches source comments — count unique ids or data: URIs instead"
metadata:
  node_type: memory
  type: reference
  originSessionId: 0636a502-1c54-4b60-a79a-4e1d23324e7e
  hub: hub_ci-probe-design
  visibility: public
---

**`grep -c` on a built JS bundle is a lie. It cost me two unnecessary PRs on 2026-07-12.**

A production bundle is effectively **one line**, so `grep -c "needle" bundle.js` returns `1` if the needle appears *anywhere* — it is a presence check, not a count. Worse, it matches **source comments preserved in the bundle**, not just data.

I ran `grep -c "rvo-bestelbus" launchpad-main.js` → `1` → concluded LaunchPad was eagerly shipping the 1.9MB RVO icon pack *and* duplicating it in the lazy chunk. Wrong on both counts: the match was **my own code comment** ("distinct icons can share an identical SVG payload (rvo-bestelbus/rvo-bus, …)"). RVO was already lazy. I shipped nc-vue PRs #176 and #180 on that false premise (the changes were defensible anyway — see below — but the evidence was fabricated by a bad tool).

**Do this instead** — count unique identifiers or the actual payload:

```bash
grep -o 'rvo-[a-z0-9-]*' bundle.js | sort -u | wc -l   # 1163 = whole set inlined; 2 = a comment
grep -o 'data:image/svg' bundle.js | wc -l             # the real payload count
```

Corroborate with **bundle size before/after**. If a "fix" that supposedly removes 1.9MB leaves `main.js` at 9.2MB both times, the 1.9MB was never there.

**Healthy reference numbers** (nc-vue NL Design sets): eager entry bundle should show ~330 data: URIs / ~270 `og-` ids (Gemeente 257 + Den Haag 70, ~405KB, eager BY DESIGN) and **0 `rvo-` ids**; the lazy `<app>-cn-icons-rvo.js` chunk holds 1163.

**The residual truth:** the eager *edge* did exist in the module graph (`barrel → components/index.js → CnIconPicker/index.js → nlDesignIcons.js → icons/index.js → rvo.js`), and every consumer relied on its own bundler proving that re-export unused. Removing it (#176 + #180) makes the guarantee structural rather than per-consumer, which is right for a 1.9MB payload — so the changes stand, on a different rationale. Corrections posted on both PRs.

See [[consumer-splitchunks-defeats-ncvue-lazy-chunks]], [[ncvue-icon-browser-url-icon-injection]].
