---
name: api-green-is-not-ui-green
description: "One session, three wrong UI measurements — no browser opened, then a half-loaded page read as broken, then a working fix declared inert because the browser ran a cached bundle"
metadata:
  node_type: memory
  type: feedback
  originSessionId: af98c554-fde1-4406-bcc3-a71bb68d5142
  modified: 2026-07-28T17:01:57.465Z
  hub: working-style
  visibility: public
---

2026-07-28. Four mistakes in sequence, all about **what counts as evidence for a UI claim**.
The code was fine every time; my measurement environment was not.

## 1. "Tested e2e" without ever opening a browser

I reported a hydra session as "everything tested e2e" on a live pipeline dispatch, 57 green
gates, 24/24 unit tests. Ruben asked: **"Did you visually test through openbuild UI?"** I
had not. "e2e" means through the surface a human uses — a pipeline that dispatches and a
control plane that renders are two different claims. Same rule as
[[test-through-ui-not-api]].

## 2. Read a half-loaded page as broken rendering

Filed openbuild#49 claiming "Untitled application", register `openbuild--`, KPIs stuck
loading. The host was thrashing (swap exhausted, load ~200 from other sessions' e2e suites)
and I was seeing **pre-fetch placeholders**. Idle retest with a 20s settle: everything
rendered correctly, 404 handled with a proper banner. 🔑 **A placeholder is not a defect** —
check `uptime` / `free -m`, reload, confirm it reproduces before filing.

## 3. Declared a WORKING fix inert, because the browser ran a cached bundle

The one real defect (same record fetched 10× per load) I fixed — then "proved" the fix did
nothing: instrumentation showed `helper invocations = 0` with 9 requests still going out. I
publicly retracted the fix and blamed nc-vue.

🔑🔥 **`docker cp` of new JS does NOT change Nextcloud's `?v=` cache-buster, and NC serves
app assets immutable** — so the browser kept executing the PRE-FIX bundle. `calls = 0` was
literally true and completely misleading: my code wasn't in the JS being run.
[[nc-immutable-cache-bust]] — I had cited this trap earlier in the same session
and still fell into it.

Re-measured in a browser context that had **never loaded the instance**: cold load 9–10 → 3,
SPA navigation 6 → 1. The fix worked all along.

## 4. Grepped a minified bundle for a source identifier

`grep -c fetchApplicationRecord dist.js` → 0, which I nearly read as "not deployed". Webpack
mangles identifiers; absence proves nothing. Compare `md5sum` built-vs-served instead.

## 5. A green unit suite can prove NOTHING about the library it stubs

launchpad's `vitest.config.js:101` aliases `@conduction/nextcloud-vue` to
`tests/vitest/stubs/conduction-nextcloud-vue.js` (14.5 KB, 81 exports) — because the
library's CJS bundle `require()`s `.vue` files Vite's transform can't consume. Legitimate
reason, but the consequence is that **none of launchpad's 624 unit tests exercise the real
library**. The suite structurally cannot catch a breaking prop change, a renamed event, or
a component that renders nothing.

Not hypothetical: the vue3 line once shipped a dist where webpack tree-shook away the
render wiring and **every `Cn` component rendered as a silent comment node** — blank app,
zero console errors ([[ncvue-dist-sideeffects-treeshake-empty-render]]). A green
unit run would have said nothing, because the stub renders fine. Only e2e saw it.

🔑 A green unit suite is evidence that **the stub** works. Whenever a suite aliases or mocks
a dependency, state the consequence next to the alias, not just the reason — otherwise the
next reader treats `624/624` as integration coverage.

Same shape as the other traps this session: **a plausible causal story the plumbing quietly
invalidates.** "Release succeeded" ≠ published, `npm install` ≠ upgraded (a lockfile pins the
resolved prerelease; a caret won't move it), green unit suite ≠ library works. Before
believing a signal, check the mechanism that would make it true is actually connected.

## How to verify a JS change on the dev instance

1. `md5sum` your build vs the served file — proves the file landed.
2. Use a **fresh browser context** (an unused browser-N) — sidesteps `?v=` entirely.
3. Give the page a real settle window (10–20s) before asserting.
4. Prefer **timing-independent evidence** (a network-log count) over anything that depends
   on when you looked. The only finding of mine that survived all four errors was the one
   visible in the network log regardless of timing.

Do not bump the app version to bust the cache — that triggers `needsDbUpgrade`
([[docker-cp-appbump-triggers-occ-upgrade-and-shillinq-repair-storm]]). And don't
run `occ maintenance:repair --include-expensive` after a JS copy; it isn't needed and held
the instance in maintenance mode 15+ min.

## 🔥🔥🔥 2026-08-11 — the SHARED dev container is a STALE INSTRUMENT, not a test bed

decidesk: `js/decidesk-main.js` in the shared container was **built 2026-07-18
against source dated 2026-08-11** — roughly **3.5 weeks stale**. An agent observed
a deep link bouncing to `/meetings`, wrote a confident root-cause fix for
`applyDefaultViewPreference`, then found an **existing CI-passing test asserting
the opposite** — and traced its own observation to a walkthrough modal plus that
stale bundle.
🔑🔥 **The shared dev container is NOT a valid instrument for UI diagnosis.**
Check the bundle's build date against the source before believing anything you
see in it. Generalises the known trap: `docker cp`-ing JS does not change NC's
`?v=`, so the browser keeps running the pre-fix bundle.
🔑 The tell that saved it: **an existing, passing test that asserts the opposite
of what you just "found".** Treat that as a stop signal, not as a test to fix.

## ✅ 28 widgets silently rendered the WRONG ICON — and the gate found it

decidesk gate-55, one idiom repeated 28×: detail-page widget `icon` fields were
written as **vue-material-design-icons FILE NAMES** (`GiftOutline`,
`OfficeBuildingOutline`) rather than **keys of the shared widget registry**.
`CnWidgetIcon` resolves `DASHBOARD_ICONS[name] || DASHBOARD_ICONS['ViewDashboard']`
— **the app's own `registerIcons()` is not consulted on that path** — so all 28
fell through to the generic dashboard glyph. 124 of 152 icons already used
registry keys; these 28 were drift.
⚠️ Two replacement keys were themselves unregistered, and **gate-60 caught them on
the very next run** (an unregistered name renders **no** icon at all). A gate
catching the fix's own drift is the system working.

## ✅ Both-directions proof for a sort order, and a nonexistent property
`_order[@self.created]=desc` genuinely inverts the window; **`_order[created]`
does nothing — `asc` and `desc` returned BYTE-IDENTICAL unsorted output**, because
it names a JSON property that does not exist. 🔑 A sort parameter that is silently
ignored looks exactly like a sort that had no effect on this data.
