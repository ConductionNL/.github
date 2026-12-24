---
name: the-shared-browser-caches-app-js-across-renders
description: The shared playwright-mcp browser keeps its HTTP cache across sessions; clearCookies does not clear it, so a render after an app rebuild can show the OLD JS and make merged fixes look missing; render in a fresh browser.newContext()
metadata:
  type: reference
  hub: hub_tests-e2e-playwright
  visibility: public
---
15 Dec 2026, conduction demo on :8810. After a rebuild with launchpad #4387 and #4407 (white hex digits, More button docked inside the hero), the render still showed the old dashboard. The container had the new JS (`grep headerActionsDock custom_apps/launchpad/js/*.js`), but the shared playwright-mcp browser served cached app bundles. `page.context().clearCookies()` clears the session, not the HTTP cache.

**Rule:** for a render check after a rebuild, open a fresh context: `const ctx = await page.context().browser().newContext({viewport, locale:'nl-NL'}); const p = await ctx.newPage(); ... await ctx.close()`. Setting `locale` also stops Nextcloud from taking English from the browser at a first sign-in.

**Before reporting "fix not visible":** first check that the served app contains the fix (grep the built js in the container), then render in a fresh context. Related: [[dev-instance-unversioned-js-stale-bundle]] (same trap on the dev instance), [[pkill-by-name-kills-other-sessions-runs]], [[the-instrument-answers-about-something-adjacent]].
