---
name: an-a11y-checker-is-lenient-until-proven-otherwise
description: "Five ways a contrast and layout checker reported a clean site that was not: alpha, veils, gradients, closed details, and redirect stubs"
metadata:
  node_type: memory
  type: reference
  hub: hub_ui-layer-traps
  visibility: public
---

Building the conduction.nl mobile and dark-mode review on 2026-09-19/20 took
**five instrument corrections**. Four made the checker too KIND, one too
alarmist. Every one produced a confident, specific, wrong number first.

🔴 **Alpha is not decoration.** `color: rgba(255,255,255,0.55)` is painted as a
blend with what is behind it. Taking the RGB triple and dropping the alpha
scored a fixture case at ~14:1 that a reader sees at **1.76:1**. Composite the
foreground over the resolved background. Same for borders.

🔴 **A translucent fill is a real layer.** Resolving past `background:
rgba(255,255,255,0.85)` to the surface underneath made white ink on a
near-white veil read as a pass (actually **1.35:1**). Collect veils on the way
up and composite them back down.

🔴 **A gradient is measurable, not unmeasurable.** Parse the colour stops and
judge against the WORST one. Skipping them means whole surfaces are never
checked, and "0 findings" then means "0 findings among the things I looked at".

🔴🔥 **Content inside a closed `<details>` keeps a full layout box** and reports
`display: block`, `visibility: visible`, `opacity: 1`, and even
`content-visibility: visible` on the child. Only **`Element.checkVisibility()`**
knows better. Six of seven accordions on /quality/ are closed, and every
collapsed answer was counted as on-screen, inventing text-overlap and contrast
findings. Ask the browser, do not infer from three properties.

🔴🔥 **The sweep followed redirect stubs off-site.** 118 of 779 build routes are
meta-refresh stubs. The browser follows them, so findings were filed under the
stub: internally that double-counts the target, and `/openconnector/` made the
sweep report **openconnector.conduction.nl's** defects as ours. After `goto`,
compare `page.url()` to the base and skip if it moved.

## What actually makes a checker trustworthy

🔑 **A control per check, plus a NEGATIVE control.** `a11y-selftest.spec.js`
runs every check against a page built to break it and fails if any stays
silent. The negative control (a closed accordion whose contents must never be
reported) is what catches a checker that has become indiscriminate; without it
the suite rewards reporting everything. Prove it discriminates by MUTATION:
disabling `checkVisibility()` must turn the negative control red.

🔑 **Put the instrument in the repo, not a scratch directory.** A session
teardown wiped the first one mid-review, taking the findings with it. It now
lives at `e2e/a11y-checks.js` (shared by gate and sweep so they cannot drift),
`e2e/a11y-selftest.spec.js`, `e2e/a11y.spec.js`, `scripts/a11y-sweep.mjs`.

🔑 **Gate on what you fixed; name exceptions by value.** The gate blocks on
invisible text, sub-3:1 contrast and unreachable content, and allows two brand
colours by exact rgb rather than suppressing a whole check, so the exception
stays narrow and visible in review. Gating the site-wide target-size and 11px
eyebrow debt would just teach everyone to ignore it.

Related: [[the-sitemap-is-not-the-list-of-all-pages]],
[[verify-a-colour-against-every-surface-it-lands-on]],
[[the-instrument-answers-about-something-adjacent]].

Two more checker errors from the same review (2026-09-21..24): (6) target-size measured the 16x16 checkbox instead of its `label[for]` (305x44), so every labelled checkbox was a phantom SC 2.5.8 finding (42 per mobile page, 4 real). Union the control's box with its label's. (7) The focus check sampled `controls.slice(0, 40)` per page in DOM order; /academy/ has 179 controls and a real 1.97:1 ring (`HiddenGame .openerButton` on /apps/integriq/) was only found at limit 400. A sample limit is a claim about coverage: raise it for verification. Also: overloading the local server with 6 lanes returned HTTP 404 for 543 loads (95 routes unmeasured); 3 lanes was clean.
