---
name: collecting-a-spec-is-not-running-it
description: playwright test --list proves a spec parses and nothing else; running the ADR-114 chrome specs for the first time failed 8 of 11 across two apps.
metadata:
  type: reference
  node_type: memory
  hub: hub_tests-runs-that-never-ran
  visibility: public
---

`playwright test --list` was used as the acceptance check for 17 chrome specs
across the ADR-114 rollout. It proves the file **parses and collects**. It says
nothing about whether a single assertion holds.

First actual run: **planninq 3 of 6 failed, keepiq 5 of 5 failed.** Three
distinct defects, every one of them shipped into all 17 specs:

1. 🔴 **The `cn-nav-*` testids are on the `<li class="app-navigation-entry-wrapper">`,
   not the `<a class="app-navigation-entry-link">` inside it.** `.click()`
   resolves the locator and then never becomes actionable → a 30s timeout that
   reads like broken navigation; `toHaveAttribute('href', …)` returns `null`.
   🔑 `.locator('[data-testid="cn-nav-entry-X"] a').first()`.
2. 🔴 **On a FRESH instance the setup wizard modal intercepts pointer events**
   ("subtree intercepts pointer events"). Every CLICK test fails, every URL
   navigation passes — so the suite looks two-thirds healthy and the cause is
   invisible. Dismiss it in `beforeEach`: `[data-testid="cn-modal"]` →
   `getByRole('button', {name: 'Close'})`.
3. 🔴 **`getByText('Open', {exact:false})` matched the SVG
   `<title>Opens in a new tab</title>`** on an external-link icon — attached,
   hidden, unrelated. Scope single-word probes to `main, .app-content`.

App-specific, same class: **keepiq redirects every route to /lock until a vault
exists**, and `cn-nav` is then present-but-hidden. Worse, **a full page load
RE-LOCKS the vault**, so unlocking in `beforeEach` is not enough — every
`page.goto()` needs it. Related: [[an-unscoped-list-item-selector-matches-the-nextcloud-user-menu]] (attached-but-hidden is the
recurring shape).

🔑 Run one app end to end before writing the same spec 17 times.
