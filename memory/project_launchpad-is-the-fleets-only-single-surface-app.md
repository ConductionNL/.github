---
name: launchpad-is-the-fleets-only-single-surface-app
description: launchpad has no vue-router and does not root on CnAppRoot, so it declares nine manifest pages and serves one; the tier-3 change that would fix it is now filed
metadata:
  type: project
  node_type: memory
  hub: hub_programmes
  visibility: public
---

**launchpad declares nine pages in `src/manifest.json` and serves ONE.**
`/store`, `/reports` and `/flows` each redirect to `/dashboard`;
`/reports/dashboards` renders the workspace grid. Measured in a browser on the
2026-09-05 development push run.

Why, and all of it deliberate:

- **No vue-router at all.** `createRouter` appears nowhere in `src/`.
  Navigation is Pinia state — `dashboard.js`, `orgNavigation.js` — switching
  what the grid shows in place, never touching the URL.
- **The only app in the fleet that does not root on `CnAppRoot`.** learniq,
  stackiq, integriq, dossiq, opencatalogi all do. `App.vue` records the
  decision where it writes its own skip link, because not rooting on
  `NcContent` means not inheriting Nextcloud's.
- `WorkspaceApp.vue` owns five regions (sidebar backdrop, hamburger strip,
  grid, branded `DashboardFooter`). `#launchpad-main-content` carries BOTH the
  WCAG 2.2 bypass target and the quick-search Esc contract.

🔑 **gate-107 reads the MANIFEST and reported 5 of 5 chrome items.** It cannot
see that nothing routes them. `feat(chrome): give launchpad a Store` took it
from 4 of 5 to 5 of 5 in an app with no router.

🔑 **`tests/e2e/app-chrome.spec.ts` has NEVER passed.** It landed 2026-09-03
asserting `[data-testid="cn-nav"]`, and that is the run in which launchpad
first went red. Retargeting it to `.workspace-shell` only moved the failure
onto the true cause.

✅ `main.js` had named `launchpad-manifest-tier-3` since Tier 1 adoption and it
was never filed. Filed 2026-09-05 at `openspec/changes/launchpad-manifest-tier-3/`,
with the three decisions it needs first: whether `CnAppRoot` hosts
`WorkspaceApp` or the reverse, which shell owns the single skip link, and
whether a dashboard finally gets a URL (`dashboard-deeplinking` wants one). The
four route-dependent assertions are `test.fail()` against it — Playwright fails
the run when a `test.fail()` test passes, so routing turns them red until the
markers come off.

Related: [[a-gate-finding-is-a-question-not-an-instruction]],
[[retiring-a-menu-entry-breaks-the-e2e-that-asserts-it]].
