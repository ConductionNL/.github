---
name: nextcloud-first-run-wizard-eats-e2e-keystrokes
description: Nextcloud's firstrunwizard renders a full-screen modal on every FRESH instance and swallows clicks and keystrokes, failing Playwright specs with symptoms that never name it
metadata:
  type: reference
  node_type: memory
  hub: hub_tests-e2e-playwright
  visibility: public
---

`firstrunwizard` ships **enabled** in Nextcloud. On a fresh instance — which is
exactly what CI provisions and what a disposable local rig is — it renders a
full-screen modal ("A collaboration platform that puts you in control") over
the app on first load.

It does not merely obscure the page. **It eats keystrokes.** Measured on
launchpad 2026-08-19: `Escape` closed the wizard instead of clearing the search
bar, so "Escape clears the query" failed with the query still present. 7 of 9
`tile-quick-search` specs failed with it up. Not one failure named the modal —
they read as broken features (timeouts, "element is outside of the viewport"
through 23 click retries, clicks that never land).

It had also been mistaken for permanent product failure: six spec files sat in
`playwright.config.ts` `testIgnore` with recorded reasons like "4 of 4 fail at
47s". After dismissing the wizard, `allow-personal-dashboards-flag` went
**0/2 → 4/4 green**.

🔑 **Dismissal is a SERVER-SIDE user preference, not localStorage**, so a fresh
browser context does NOT re-trigger it and ONE call in `global-setup` fixes
every spec:

```
DELETE /index.php/apps/firstrunwizard/wizard
```

with header `requesttoken` read from `head[data-requesttoken]` (verified
present in NC 34). Best-effort: 404 when the app is disabled is fine.

⚠️ Applies to EVERY Conduction app's Playwright suite, not just launchpad —
they all provision fresh instances.

See [[a-fixture-that-never-starts-skips-two-thirds-of-a-suite]] and
[[a-first-open-modal-covers-the-canvas-in-every-ci-run]].
