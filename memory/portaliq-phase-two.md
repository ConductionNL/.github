---
name: portaliq-phase-two
description: "Portaliq phase two — the fleet's headless CMS (08-15)"
metadata:
  type: reference
  node_type: memory
  hub: hub_patterns-research-and-reasoning
  visibility: public
---
# Portaliq phase two — the fleet's headless CMS (08-15)

Portaliq is the fleet's **CMS**, headless by design, able to serve its own
portal for clients without a separate Docusaurus site. The unit it serves is a
**`portal`** (an Organisation may own several); `website` was the first draft's
word and is gone everywhere. ADR-084 (built-in renderer), ADR-086 (headless
CMS), ADR-046 (portal contribution contract).

Branch `feat/portaliq-headless-cms`, PR ConductionNL/portaliq#114.

## Shipped and live-verified on a disposable rig (:8321)

- Multi-portal host resolution with **no default/fallback** — an unknown host
  is 404, proved in both directions.
- Verified custom domains (the guard; the DNS TXT check that SETS the flag is
  not built).
- Markdown-as-source page bodies plus the 12-column widget grid.
- Audience-keyed caching with **event-driven invalidation** on OR write events.
- Sanitisation, public-widget gating, and a renderer that boots with `OC`/`OCA`
  /`OCP` deleted.
- Headlessness proved by a Docusaurus build that reached only `/api/content/`.
- **Admin UI** (Portals / Menus / Pages / Glossary), declared in
  `src/manifest.json` on the shared manifest runtime. "Add Portal" opens a
  schema-generated Create Portal form.

25 e2e passing, 500 PHPUnit tests / 1550 assertions.

## Specified but NOT implemented — say so, do not imply otherwise

- **Theming renders nothing.** The theme is a class with no tokens behind it,
  so two differently-themed portals look identical (`portal-theme-application`).
- **Per-portal authentication is declared in the schema and enforced nowhere.**
  Every portal behaves as `public` read-only, which *happens* to match the
  specified fail-closed default. That is a coincidence, not an implementation.
- The admin surface enforces none of `portal-cms-admin-ui`'s publish-time
  rules: no route-uniqueness check, no "published portal needs a page at `/`",
  no domain-verification trigger.

## Open work

P0 verify the 12 contributing apps' journeys on a multi-app rig · P1a login
path on the new renderer · P1b contribution bridge (highest value) · P2 theme
tokens · P3 parity vs the old React portal at :8306 · P4 Docusaurus plugin as
a publishable package · P5 the dangling ADR-046 reference fleet-wide.

## Traps this programme produced

[[admin-build-deletes-sibling-bundles]] ·
[[idempotent-seeder-hides-a-property-rename]] ·
[[local-gate-suite-56-commits-stale]] ·
[[a-gate-can-decide-nothing]] ·
[[unpinned-cross-repo-dep-makes-green-stale]]

## Traps, in full (moved out of MEMORY.md to keep the index in budget)

- 🔴🔥🔥🔥 **A GATE CAN BE PRESENT AND DECIDE NOTHING** → [gate-decides-nothing](reference_a-gate-can-decide-nothing.md): an allow-list ANDed with a hard-coded condition — mutating the list **PASSED**. 🔑 a first-run-green suite deserves mutation testing.
- 🔴🔥🔥🔥 **OR is installed UNPINNED at CI time — it reds another repo's suite with NO commit there** → [unpinned-dep-stale-green](reference_unpinned-cross-repo-dep-makes-green-stale.md). 🔑 **`php -l` + grep are SYNTAX checks, neither runs a test.**
- 🔴🔥🔥 **A theme class with no tokens behind it** — two "differently themed" sites computed the SAME colour, and a test asserting the class STRING passed for weeks. 🔑 **assert the COMPUTED value.** ⚠️ 44 themiq themes share NO common token vocabulary (vng vs venray: zero overlap) — chain the `var()` fallbacks. ⚠️ **phpcs.xml scans `lib` only.**
- 🔴🔥🔥🔥 **`build:admin` DELETED the sibling site bundle; the page rendered an EMPTY DIV with NO console error** → [sibling-bundles](reference_admin-build-deletes-sibling-bundles.md): the `output.clean` keep-list named the older bundle only and its comment **predicted this bug**. 🔑 **`children.length === 0` is the only tell.**
- 🔴🔥🔥🔥 **A create-only idempotent seeder printed "Seed complete." over a DARK portal** → [seeder-hides-rename](reference_idempotent-seeder-hides-a-property-rename.md): after a rename all 11 fixtures matched by key and were **skipped**. 🔑 **assert the property the READER filters on.** ⚠️ **OR `PUT` MERGES** and **silently no-ops without REQUIRED fields**.
- 🔴🔥🔥 **`playwright … ; echo EXIT=$?` after a tail reports the TAIL's exit** — a **4-failed** run printed `EXIT=0`; `--reporter=line|tail` showed **"6 passed" of 25**. 🔑 `--reporter=list`; capture PW's own exit.
- 🔴🔥🔥🔥 **My local hydra-gates was 56 COMMITS STALE — a DIFFERENT instrument agreeing with CI on the failing JOB list and disagreeing on every count** → [stale-gate-suite](reference_local-gate-suite-56-commits-stale.md); gate-82 **did not exist** in it. 🔑 `git archive origin/main hydra-gates`; **`HYDRA_GATE_BASE_REF`** or NO diff is computed. 🔑 **run it on the BASE TREE before owning a finding.**
- 🔴🔥🔥🔥 **A `CONFLICTING` PR runs NO `pull_request` CI AT ALL** — no merge ref, so **`/commits/<sha>/check-runs` = 0**: not pending, not green, NOTHING; waiting never ends. ⚠️ **`gh run list --limit 1` then shows the PREVIOUS commit's failure as current** — select by `headSha`. 🔑 **read `gh pr view --json mergeable` after every push, before any result.**
- 🔴🔥🔥 **12/12 apps conform to ADR-046 but only PORTALIQ publishes an ANONYMOUS surface** — leaf apps target authenticated audiences, so the public bridge correctly returns ONE contribution: the contract working, not the bridge failing. 🔴 **the tab title said "Nextcloud"** on a white-label portal — invisible to every screenshot.
- 🔴🔥🔥🔥 **…and `RENDER_AS_PUBLIC` put NEXTCLOUD'S OWN VISIBLE HEADER above the white-label portal** → [render-as-public-chrome](reference_render-as-public-leaks-nextcloud-chrome.md): logo + instance title, 108x33 at the top, anonymous. **Hid the same way as the tab title — every check inspected the CONTENT area.** ✅ `RENDER_AS_BASE` (not `BLANK`, which drops the assets too); fix EVERY public route + the catch-all. 🔑 assert the absence of the **WORD**, not just the element.

## 2026-08-15/16 — debt session (portaliq#144, #146)

- ✅ **per-portal auth is ENFORCED on content now.** `authentication.modes` had
  been declared, documented, echoed and read by NOTHING; a `modes:["digid"]`
  portal served menus, pages and full page BODIES anonymously (all 200).
  Gated in `ContentController` at five call sites → 401 `private, no-store`.
  **`site()` is deliberately NOT gated — the door is public, the rooms are
  not**, or a private portal is unreachable rather than protected.
  `minTrust` → 403 (not 401): re-authenticating by the same means would loop.
  Absent `authentication` still means public, so no existing site went dark.
- ✅ **anonymous `/portal/api/session` answers 200 `{authenticated:false}`**
  (was 401 → a console error on every public page load). A bearer that is
  PRESENT and unresolved is still 401.
- ✅ **the docs capture suite had NO LOGIN** — the admin track timed out at 90s
  and the user track "passed" by screenshotting the LOGIN PAGE and publishing
  it as `01-first-launch.png`. `signIn()` must be IDEMPOTENT: Playwright runs
  the outer `beforeEach` then the describe-level one, and re-entering the login
  flow on an authenticated session is where it hung.
- 📏 e2e 47→56 passed, 8→1 failed of 58. **5 of the 8 were MY OWN brute-force
  throttle (429)**, not product debt → [[local-e2e-failures-were-my-own-throttle]].
- 🔴 **the one remaining red is real**: `portal-document-download` hits OR's
  ENTITY-level RBAC (`hasRbacPermission` denies any HTTP caller with no NC
  user), independent of schema `authorization`. That is ADR-085's third
  population; it needs an OR machine identity. Fails identically on development.

## Traps promoted out of MEMORY.md (2026-08-16 compaction)

These three were one-liners in the index; the index now points here instead.
- 🔴🔥🔥🔥 **A CONFIG FIELD CAN BE DECLARED, DOCUMENTED, ECHOED AND ENFORCED NOWHERE** → [declared-config-enforced-nowhere](reference_declared-config-enforced-nowhere.md): `modes=digid` still served page BODIES anonymously. 🔑 **grep who READS it, set the restrictive value, WATCH IT SUCCEED.** ⚠️ **DOOR public, ROOMS not**; fail closed to CURRENT behaviour; refusals `private, no-store`; gate EVERY call site.
- 🔴🔥🔥 **MY OWN e2e RUNS TRIPPED THE THROTTLE (429), READING AS PRODUCT DEBT** → [e2e-throttle](reference_local-e2e-failures-were-my-own-throttle.md) — 5 of 8 'pre-existing' failures. 🔑 check 429 first; reset the **HOST** ip; run it INSIDE the container as control. ⚠️ **a screenshot test with NO LOGIN photographed the login page and reported success** — look at the BYTES.
- 🔴🔥🔥🔥 **TWO WHITE-LABEL LEAKS, BOTH INVISIBLE TO CONTENT-AREA CHECKS**: the tab title said "Nextcloud", and `RENDER_AS_PUBLIC` put NC's **visible header** (logo + instance title) above the portal → [render-as-public-chrome](reference_render-as-public-leaks-nextcloud-chrome.md). ✅ `RENDER_AS_BASE` (not `BLANK` — it drops the assets); fix **every** public route + the catch-all; assert the absence of the **WORD**, not just the element.
