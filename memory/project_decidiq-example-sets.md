---
name: decidiq-example-sets
description: Decidiq stopped planting 334 unchosen objects on install; the wizard now asks which of four example sets to load. Chain link 1 of a programme to de-domain the app.
metadata:
  node_type: memory
  type: project
  originSessionId: 24a9e268-e1c2-4c5d-90e6-ac14b5b127bc
  modified: 2026-08-30T21:23:07.325Z
  hub: hub_programmes
  visibility: public
---

**Started 2026-08-30. Chain link 1 of a programme Ruben framed as: "there should
be no government or VvE code, none. It should all be configuration for all
cases including corporations and verenigingen. These configurations are what is
loaded with seeds."**

## What landed (decidiq PR #1024, branch `feat/seed-profiles`)

Installing decidiq planted **334 objects nobody asked for**: every one of the 26
`register.d` fragments carried its own `x-openregister.seedData`, and
`SettingsService::loadConfiguration()` merges all of them. A municipality got
the VvE data; a VvE got the council data.

Fragments now declare **schemas only**. Objects live in
`lib/Settings/profiles/*.json`, one file per example set, imported only when an
operator picks one in the setup wizard.

| set | objects |
|---|---|
| municipality | 199 |
| corporate | 91 |
| association (VvE) | 56 |
| works-council | 45 (newly authored) |

🔑 **A set is a CLOSURE, not a partition.** The seeds cross-reference by slug and
the graph has one component of 170 objects tangling municipal, corporate and
association bodies, so no partition exists. Each set is anchored on its
governance bodies then closed over OUTBOUND references. Sets overlap (15
objects). Verified: 334/334 classified, 0 dangling, 0 orphans.

Mechanism detail in [[a-profile-descriptor-must-not-declare-its-register]].

## Verified on a clean instance

A fresh install plants **0** objects (was 334). Each set imports completely
(199/199, 56/56, 91/91, 45/45), is idempotent, and leaves the register row
byte-identical.

## Defects this surfaced, all fixed

- 3 seeds keyed on `regulation`, which is **learniq's** schema; decidiq's is
  `regeling` (slug lookup is cross-app with multitenancy off)
- `Regeling.status` was required AND lifecycle-driven but never declared as a
  property, so no magic-table column existed and the lifecycle could never
  advance
- 6 invalid enum values; 2 bodies missing required `domain`
- works-council seeds described a **city council** (null-UUID director, a
  raadsvergadering as the overlegvergadering)
- [[a-37-character-slug-cannot-be-referenced]]
- [[a-check-whose-page-is-too-small-blames-the-import]]
- `ci-seed.sh` posted the renamed `skip-demo-data` action; it tolerates a 404
  there, so the wizard would have stayed open and modal-masked every click

## Still to do (the rest of the programme)

**Chain link 2:** generic per-body governance configuration retiring the VvE 4
(`VveConfiguration`, `VveDecisionTemplate`, `ModelreglementPreset`,
`KascommissieVerklaring`), plus the **missing `Decision templates` settings
page** — the unified `decision-template` schema holds 84 rows and has no UI at
all, while the gear still points at the superseded VvE copies.

**Chain link 3:** Woo/DiWoo mapping moves to integriq (2 schemas, 9 seeds whose
TOOI URIs are literal `c_PLACEHOLDER_`).

**Links 4+:** the ~29 remaining Dutch-government schemas
(`Raadsinformatiebrief`, `MondelingeVraag`, `Toezegging`, `Regeling`,
`Geheimhouding`, `Nevenfunctie`, `RoosterVanAftreden`, `PCCyclus`, `Zienswijze`,
`Advies`, …) become generic primitives, batched one fragment per PR.

⚠️ Only **2 of 329** PHP/Vue files carry a domain name. The domain-binding is
almost entirely in the DECLARATIVE core: ~35 of 91 schemas and 17 of 24
manifest fragments.

## All five PRs MERGED (2026-08-31)

- decidiq #1024 the change itself
- decidiq #1019 governance-body cross-app command seam
- decidiq #1073 follow-up, see below
- .github #649 gate-100 accepts an `example-set` offer, not just `demo-data`
- nextcloud-vue #871 [[cnsetupwizard-translated-only-the-heading]]

⚠️ **#1024's squash dropped two of the six commits**, and one of them left
`development` failing `check:schema-l10n` →
[[a-merged-pr-may-not-carry-the-commits-you-pushed]]. #1073 carried them plus a
third defect found from an upgrade warning:
[[a-repair-steps-catch-hides-a-slug-that-does-not-exist]] (RBAC backfill 0 → 22
bodies).

Verified by CONTENT in `development`, not by MERGED.

## ⚠️ The local e2e instance is not the instrument

Running the 194-spec suite locally produced 8-12 failures across
`action-items-page`, `admin-settings` and `integration-registry`. **None were
regressions.** The shared dev instance was going into maintenance mode from
ANOTHER session's `occ upgrade` mid-run, and a runaway host-side `phpunit` held
16.5GB and OOM-ed the containers.

🔑 **The authoritative answer was already published:** decidiq's `Code Quality`
workflow has an `E2E Tests (Playwright)` job, and it reported **success** on two
development commits that already contained this change (`4d1fcb7a`,
`e898cb92`). Check that before running anything locally.

⚠️ Local runs also need setup the CI seed does for itself: `occ
dav:create-calendar admin decidesk-action-items` (or every action-item spec
500s) and `htaccess.IgnoreFrontController=true`. `ci-seed.sh` skips both when
cwd is not the server root, and says so.
