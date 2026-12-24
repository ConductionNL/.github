# ADR-074: Full-Surface Playwright Coverage Baseline (and the Ban on Green-but-Dead Specs)

## Status
Proposed

## Date
2026-07-26 (fleet e2e audit)

## Context

Gate-19 enforces e2e traceability on *changed spec scenarios* (diff-scoped,
ADR-020), so the coverage *stock* never converges. The 2026-07-26 fleet
audit measured genuine rendered-UI coverage per app and found 13–95%
(hrmq 0%, shillinq ~13%, decidesk ~25%, opencatalogi ~35-40%,
openconnector/docudesk/nldesign ~45-60%, openregister pages ~77%,
openconnector index surfaces ~93% at the top), with four systemic
false-green patterns inflating apparent coverage by ~20 points:

1. **Path-form deep links on hash routers.** `page.goto('/apps/<app>/route')`
   boots the SPA at `/` — the test renders the **Dashboard** and passes
   regardless of the target page. ~1,550 lines in opencatalogi
   (gate19.spec.ts + spec-coverage.spec.ts), ~880 in openconnector
   (journeys, dead-letter-replay, webhook-signing — the latter two
   back-reference 23 spec scenarios from mount-smokes), plus openregister's
   contradictory hash/path split across its strongest suites.
2. **Conditional assertions**: `if (await x.isVisible()) { expect… }` — the
   test cannot fail on a missing section (openregister
   platform-administration-modals, docudesk admin-settings, softwarecatalog
   contract-approval-panel, opencatalogi usage-analytics).
3. **Shell-only asserts sold as coverage**: `<main>` visible + the page's own
   nav link (true on every route), `body` visible, `getByText(navLabel)`
   tautologies, `innerHTML.length > 100`.
4. **Rot**: dead routes still asserted (openregister `/chat` + `/agents`,
   removed by the chat decommission, still in 6 spec files), rename-rot
   (launchpad ×2 on `/apps/mydash`, petstore on `app-template`), stale page
   lists (openconnector manifest-pages missing 3 pages, testing 1 removed),
   zero-test ledger files (nldesign ×6), scholiq hash-URL specs that all
   land on Dashboard, byte-identical visual baselines proving two
   "different" screenshots captured the same page (opencatalogi).

Also: only some suites run in CI at all (openregister CI runs just
`tests/e2e/workflows` — mostly fixture-gated skips; softwarecatalog and
larpingapp never run Playwright in CI), and app-versions' complete suite
exists only on origin (local checkout 28 commits behind).

## Decision

1. **The coverage unit is the UI surface**: every manifest page (including
   every `manifest.d` fragment page), custom view, admin-settings panel
   section, NC dashboard widget, sidebar tab, and **every public/
   unauthenticated page** (share links, token pages — procest ×4, doriath ×3
   currently at zero) must be covered by at least one spec that (a)
   navigates there through a mechanism that provably renders it (nav-click
   or hash-form on hash routers) and (b) makes at least one **unconditional,
   page-specific rendered assertion**. Modals: every create/edit/delete
   dialog on a primary CRUD surface; edge modals may carry a reason-bearing
   exclusion.
2. **The denominator is machine-derived** from the effective manifest +
   registered settings panels, so "100%" is computable per app
   (gate-30 already builds the effective manifest — the coverage check
   joins against it).
3. **Green-but-dead patterns are defects**, enumerated and banned:
   path-form gotos on hash routers; if-guarded UI assertions;
   `<main>`/`body`/nav-label-only assertions counted as page coverage;
   specs asserting routes absent from the effective manifest; zero-test
   spec files; `@e2e` scenario tags on mount-smokes.
4. **`networkidle` is banned in Nextcloud e2e.** Nextcloud's notification
   poll keeps the network permanently busy, so
   `waitForLoadState('networkidle')` / `waitUntil:'networkidle'` **never
   settles** — every call silently consumes its entire timeout budget, and a
   `.catch(() => {})` hides the throw while still paying the cost. Two such
   waits in larpingapp's `freshNav()` made every `index-pages` test time out
   at **90s on an idle host** — indistinguishable from an app outage.
   Use `waitUntil: 'domcontentloaded'` and let explicit element assertions be
   the readiness signal.
   **Fleet exposure at HEAD (2026-07-27): 278 call-sites across 128 files in
   20 apps** — scholiq 26 files, docudesk 22, nldesign 17, openconnector 14,
   larpingapp 9, openbuild 9, doriath 5, portaliq 5, pipelinq 4, openregister
   3, and the rest 1–2 each. This is the single largest source of slow/flaky
   e2e in the fleet and a prime mechanical-gate candidate.
5. **Environment-caused runs must be distinguishable from defects.** The
   signature of an unhealthy instance is *mass `page.goto` timeouts with
   **zero** assertion-level failures*. Every app's `global-setup` therefore
   polls `status.php` and refuses to start when `needsDbUpgrade` or
   `maintenance` is true, failing loud with the offending payload, and
   retries the first (cold-opcache) page load. Landed in larpingapp +
   openregister; port fleet-wide.
4. **Suites must gate.** Every app exposes `npm run test:e2e` scoped to the
   regression project, and CI runs it. A suite that only runs on a dev
   machine is documentation, not coverage (ADR-060 test-reality).
5. **Runbook invariants**: one global-setup pattern (NC34-compatible login
   selectors, status.php health poll, storageState), env-var names
   `NEXTCLOUD_URL`/`NC_ADMIN_USER`/`NC_ADMIN_PASS`, no hard-coded
   register/schema ids, fixture-seeding over skip-guards (a spec that
   `test.skip`s on missing seed data must seed it instead — skip-to-green
   is pattern 2 in disguise).
6. **Gate evolution**: gate-19 stays diff-scoped for scenarios; a new
   surface-coverage check (per app, non-diff-scoped, ratchet-style like
   gate-29: coverage % must not decrease, new surfaces must arrive covered)
   closes the stock problem incrementally.

## Fleet remediation order (from the audit)

P0: hrmq (0%), app-versions (sync local checkout with origin — suite
exists), fix the false-green suites (opencatalogi ×2 files, openconnector
×3, openregister router-mode contradiction + dead chat/agents specs,
scholiq hash URLs, launchpad/petstore rename-rot). P1: public token pages
(procest, doriath), flagship zero-coverage pages (hermiq Chat,
softwarecatalog Modules/Diensten/Suites, larpingapp SkillTree, openconnector
SynchronizationDetail/RuleDetail). P2: detail-page long tail + admin panels
+ modal families. Full per-app matrices live in the sweep report.

## Related
ADR-008, ADR-020, ADR-060 (test reality / phantom green), gate-19, gate-26,
gate-30; `FLEET-DRIFT-SWEEP-2026-07-26.md` (audit data).
