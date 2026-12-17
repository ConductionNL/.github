---
name: app-versions-market-deepdive-2026-07-23
description: "App Versions (app_versions) market deepdive 2026-07-23/24 — research logged to spectr register 2444, 10 ff specs built+merged+archived, 2 defects caught by live verification"
metadata:
  node_type: memory
  type: project
  originSessionId: 2ea3af86-c541-4be0-b92f-4cd9176f521b
  modified: 2026-07-24T02:28:51.781Z
  hub: hub_programmes
  visibility: public
---

**2026-07-23/24 — App Versions (`app_versions`, ConductionNL/app-versions) market
deepdive → 10 OpenSpec changes shipped to `development`.**

## Market position (verified 3-0 adversarially)
- **Core NC is forward-only, permanently.** `occ app:install` has no version
  argument; `occ app:update` is latest-only (`--allow-unstable` moves *forward*);
  AppAPI ExApp commands have no rollback/pin either. Core *declined* the feature
  (server#17615 wontfix citing irreversible DB migrations; #36940 + PR #40857
  unmerged). 7-year-open lane → durable moat.
- **Demand proven by analogue:** WP Rollback = 300k+ active installs, 4.9/5 (214
  reviews) for exactly this. Its loved feature = changelog-in-rollback-screen;
  its paywall = off-repo installs (which App Versions gives away free via
  GitHub/Codeberg + PAT).
- **Universal unsolved hazard:** files roll back, schemas don't. Every analogue
  punts to admin backups. Shaped the migration-safety spec.

## Where the research lives
🔑 User meant **the spectr app in OpenBuild** = NC register **2444** magic tables
(NOT the postgres intelligence-db — [[spectr-storage-and-hermiq-research-logged]]
describes the *other* store). Tagged `sourceRef = deepdive-2026-07-23-app-versions`:
1 app object + **10 competitors + 22 canonical features + 10 insights**.
🔥 `competitor` schema **requires `productLine`** → 400 without it. Long POST loops
time out the 2-min Bash cap mid-batch and leave a partial row → always recount and
de-dup by slug afterwards.

## Shipped (all impl + archive merged to development)
audit-trail(#85/#86) · pat-expiry-warnings(#87/#88) · discovery-search-ui(#89/#90) ·
changelog-visibility(#91/#92) · version-pinning(#93/#94) · sha-pinning(#95/#96) ·
migration-safety-guard(#97/#100) · occ-cli-commands(#101/#102) ·
auto-update-policies(#103/#104) · artifact-cache(#105/#106). Zero pending changes;
13 canonical specs. Suite 131 → **486 tests**. App version 1.0.0 → 1.4.0.
Deferred + filed: ExApp version management (#84), softwarecatalog discovery (#24).

## 🔥 Two defects the agents shipped that only *I* caught
1. **Downgrade guard crashed on every refusal** (l10n placeholders without the
   parameter array) — PR #108. See
   [[nc-l10n-placeholder-params-and-fake-drift]].
2. **`symfony/console` declared as a production dependency** by the occ-cli agent
   — a `--no-dev` build would bundle a second Symfony Console into the app's
   vendor/, which NC autoloads (shadowing class, cf.
   [[ocp-stubs-autoloaded-brick-the-instance]]). NC 34 ships v6.4.32
   itself. Moved to `require-dev` — PR #107.

**Lesson: agent-reported "tests passed" ≠ works.** Both defects sat behind green
suites; live verification on a throwaway container found them in minutes
([[isolated-nc-container-live-verify-recipe]]). Reinforces
[[verify-subagent-claims-before-filing]] and
[[orphaned-capability-defect-class]].

⚠️ Still not live-verified: the admin **UI** surfaces (pin dialogs, drift banner,
Discover tab, changelog panel, policy selector, cache badges) and any real
download path (sandbox has no App Store/forge egress).
