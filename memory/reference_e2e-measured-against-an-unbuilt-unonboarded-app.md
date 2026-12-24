---
name: e2e-measured-against-an-unbuilt-unonboarded-app
description: "A Playwright suite can fail en masse for two environment reasons that look exactly like broken application code — no `js/` build in the mounted checkout, and an app that has never completed its own first-run setup."
metadata:
  node_type: memory
  type: reference
  originSessionId: 3acf43b2-20f1-48af-832e-12382d5b4840
  modified: 2026-08-16T07:50:29.048Z
  hub: evergreen-refs
  visibility: public
---

Shillinq, 2026-08-16. Three runs of the same 53 specs against the same instance
gave three different verdicts, and only the third was about the application.

**Run 1 — 23 passed / 181 failed.** The container's bind mount pointed at a
worktree with **no `js/` directory at all**. The app served a 404 script tag, so
every page was bare Nextcloud chrome. `/js/` is gitignored, so `git status` in
that checkout was clean and nothing looked wrong.

Two traps stacked here:
- **Docker Desktop on WSL silently loses a bind mount.** `docker inspect` still
  listed the mount, and the directory inside the container was **empty**. A
  `docker restart` re-established it. Check what the CONTAINER sees
  (`docker exec … ls <mountpoint>`), never just the host path.
- Restarting the container then left Nextcloud at `needsDbUpgrade: true`,
  serving **HTTP 503** — and `occ` refuses almost every command in that state.
  `occ upgrade` fixes it.

**Run 2 — 160 passed / 77 failed**, after building and copying `js/` in. Still
not about the app: shillinq had **never completed its own setup wizard**. Until
four app-config keys are set the app renders NOTHING but a modal —
`document.querySelector('#shillinq')` is `null`, there is no `<main>`, on every
route. Dominant errors were `element(s) not found` (100) and
`toBeVisible() failed` (96), which read exactly like broken components.

**The fix belongs in `globalSetup`**, driven through the setup API rather than by
clicking the wizard — a fixture that depends on the UI it is preparing fails for
two unrelated reasons at once. And it must be **fatal**: a suite that proceeds
against an un-onboarded instance publishes a red run that reads as broken code.

🔑 **Before believing any e2e number, prove the app under test is BUILT and
SET UP.** Cheapest probe, one `page.evaluate`:
`{ hasRoot: !!document.querySelector('#<appid>'), dialogs: [...document.querySelectorAll('dialog')].map(d => d.textContent.slice(0,60)) }`.
A missing root plus a dialog is the whole diagnosis.

⚠️ **A truncated run reports a floor, not a total.** Both full runs ended with
tests marked `did not run` (30, then 86) at different points, so their pass
counts are **not comparable to each other**. Quote per-spec numbers from targeted
runs that actually completed.

⚠️ **A green setup status can contradict the user's real state.** After setup
reported `completed: true` for all five steps, the endpoint the app reads
returned `{"administrations":[],"activeAdministrationId":null}` — filed as
ConductionNL/shillinq#569. Check the endpoint the APP consumes, not the one the
wizard consumes.

Related: [[stale-node-modules-green-build-broken-app]] ·
[[playwright-skips-are-invisible-passes]] ·
[[dev-container-topology]]
