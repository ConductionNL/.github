# ADR-079: Settings Surface Placement — admin config in the NC settings framework, the gear is per-user

## Status

Proposed

## Date

2026-08-03

## Context

A user who wants to configure a Conduction app has to guess where the
configuration lives, because the fleet currently answers that question three
different ways at once. A 2026-08-03 scan of all 21 manifest-shipping apps
found:

1. **19 of 21 apps already register a Nextcloud admin settings section**
   (`lib/Settings/*Admin.php`, reachable at `/settings/admin/<app>`) — the
   platform-native, server-side-authorized home for app-level configuration.
   Only `hrmq` and `planix` ship an empty `lib/Settings/` directory.

2. **12 of those same apps ALSO ship an in-app `type: settings` page**:
   decidesk, larpingapp, nextcloud-app-template, openconnector (`AppSettings`),
   petstore, pipelinq (`SyncSettings`), portaliq, procest, scholiq, shillinq,
   softwarecatalog, zaakafhandelapp. This is a second, parallel home for the
   same concern, reachable through the app's own navigation and authorized only
   by whatever the app remembered to check.

3. **Zero apps declare `manifest.adminSettings[]`.** `CnAppNav` renders its
   auto-prepended *Admin settings* foldout entry under
   `v-if="isOwner && hasAdminSettings"` (CnAppNav.vue:229), and
   `hasAdminSettings` is false everywhere. **The entry has never rendered in
   any app.** The generic `adminSettings[]` renderer behind it, and the
   `cnOpenAdminSettings` provide/inject seam, are dead code the fleet pays for
   in every bundle.

4. **Where the in-app page IS lifted into the gear foldout, it collides with
   its own parent.** openconnector's `src/menu-layout.json` declares
   `settingsSection: ["Settings"]`, so `applySettingsSection()` moves the
   `AppSettings` page under the `NcAppNavigationSettings` foldout — whose
   button `CnAppNav` also labels "Settings" (`settingsFoldoutLabel`, default
   `t('nextcloud-vue', 'Settings')`). Live-verified on NC 8080 (2026-08-03) the
   navigation reads:

   ```
   ⚙ Settings                     ← data-testid=cn-nav-settings
      ⚙ Personal settings         ← data-testid=cn-nav-personal-settings
      ⚙ Settings                  ← data-testid=cn-nav-entry-Settings
   ```

   openbuild, by contrast, ships `settingsSection: []` — so its app
   configuration has no in-navigation home at all. Two apps, two answers,
   neither discoverable.

The gating signal is also wrong for the job. `isOwner` is computed by
`CnAppRoot` from `currentUserGroups ∩ permissions.owners` and/or a manifest
`runtime.user` owner signal — deliberately **not** `OC.isUserAdmin()`, because
*app ownership* is an OpenBuild/OpenRegister concept about who owns a virtual
app, not about who administers the instance. Instance-level configuration is an
**administrator** concern, and the fleet has no admin signal wired into the
navigation at all.

Nextcloud already solves this. `/settings/admin/<app>` is rendered by the
Nextcloud settings framework, which enforces admin (or `IDelegatedSettings`
delegation) **server-side, before the section renders**. ADR-076 already moved
the settings *backend* onto AppHost generics (`GenericAdminSettings`,
`GenericSettingsService`, `GenericSettingsSection`); what it did not settle is
where the settings *surface* lives in the UI. This ADR settles that.

## Decision

### 1. App-level configuration lives only in the Nextcloud settings framework

Instance-wide, not-per-user configuration SHALL be reachable at
`/settings/admin/<app>` via a registered `lib/Settings/*Admin.php` section
(subclassing AppHost's `GenericAdminSettings` per ADR-076). An in-app
`type: "settings"` page carrying app-level configuration is a **defect**.

The one exception is configuration that is genuinely *operational domain data*
rather than instance administration — e.g. larpingapp's `GameSettings` (per-game
rules) or pipelinq's `SyncSettings` (per-synchronisation options). Those are
domain pages that happen to be named "settings"; they stay in the main
navigation and MUST be renamed so the word "settings" does not claim the
platform meaning.

### 2. The gear foldout is per-user, plus one admin-gated link out

`NcAppNavigationSettings` — the gear at the bottom-left — SHALL contain:

- **Personal settings** (auto-prepended, opens the host's per-user
  `NcAppSettingsDialog` through `cnOpenUserSettings`). This is the user menu's
  only settings modal.
- **Admin settings** — an admin-gated **link out** to `/settings/admin/<app>`.
  It is a navigation link (`href`), not a modal: the destination is the
  Nextcloud settings page, so the app never re-implements the surface.
- Any `section: "settings"` entries the app declares for genuinely per-user
  configuration.

The *Admin settings* entry replaces the never-rendered
`isOwner && hasAdminSettings` modal entry. `cnOpenAdminSettings` and the
navigation's dependency on `manifest.adminSettings[]` are **removed** —
nothing in the fleet references them.

**The CnAppRoot dialog behind them is retired in a second step, not this one.**
Its generic renderer has one real payload: the **organisation credential
broker** (`CnCredentials scope="organisation"`), reachable only through a
`type: "organisation-credentials"` entry in `adminSettings[]`. Since no app
declares that array, the broker UI is currently **unreachable** — which is a
defect, not dead weight. Deleting the dialog would delete a
broken-but-intended feature rather than fix it. The staging is therefore:

- **Step 1 (this ADR's first cut)** — the navigation stops pointing at the
  modal and points at `/settings/admin/<app>`. `CnAppRoot`'s dialog remains
  mounted-but-unreachable exactly as today; no behaviour regresses.
- **Step 2 (DONE — nextcloud-vue#594)** — the organisation credential broker is
  re-hosted on the app's Nextcloud admin page via `CnAdminSettingsShell`'s
  `show-organisation-credentials` prop, which is where an org-wide secret store
  belongs and where Nextcloud authorizes it server-side. With it rehomed,
  `manifest.adminSettings[]`, the generic modal renderer, and
  `CnAppRoot.adminSettings.spec.js` are removed.

  The scan that justified the removal is worth recording: **0 of 21 apps
  declared `adminSettings[]` and 0 declared `credentials[]`** — the surface was
  unreachable AND had nothing to broker. It is opt-in rather than default-on for
  that reason; no app needs it today.

**This ADR is now fully satisfied.**

### 3. The admin gate is `getCurrentUser().isAdmin`, and it is UI hygiene, not enforcement

`CnAppRoot` SHALL compute the signal from `getCurrentUser()?.isAdmin`
(`@nextcloud/auth`, already a nc-vue peer dependency at `^2.0.0 || ^3.0.0`) and
pass it to `CnAppNav` as a new `isAdmin` prop. `OC.isUserAdmin()` is NOT used —
it is the legacy global, and `@nextcloud/auth` is the supported accessor for the
same fact.

**This gate hides a link; it does not protect anything.** The authorization
boundary is Nextcloud's settings framework, which refuses `/settings/admin/<app>`
server-side for non-admins. A non-admin who types the URL is stopped by the
platform, not by us. Stating this explicitly is the point: a client-side flag
that *looks* like an access check is how a UI-only guard gets mistaken for
enforcement. `isAdmin` is presentation only, and no app may treat it as an
authorization decision.

`isOwner` keeps its existing, distinct meaning (app ownership) and its existing
uses. The two signals are not interchangeable and MUST NOT be conflated.

### 4. No settings entry may be labelled with its parent's name

A `section: "settings"` entry MUST NOT be labelled "Settings" — the foldout
button already is. Apps rename to the specific surface
("Connector configuration", "Sync options"). This is the general rule behind the
`Settings › Settings` collision in Context (4).

### 5. Configuration is not a top-level navigation entry, whatever it is called

Decision 1 placed app-level configuration at `/settings/admin/<app>`. It did not
say where configuration may *not* appear, and the fleet found the gap: six apps
carry a configuration-shaped entry at the top of the main menu —
`Configuratie` (hrmq), `Administration` (openregister, opencatalogi, shillinq),
`Settings` (procest), `Templates` (docudesk). Only the last two contain the word
gate 63 looks for.

**A main-menu top-level entry MUST NOT be a configuration surface.** The test is
what the entry contains, not what it is named: an entry whose children are
instance administration, tenant administration, reference tables consumed by an
engine, template libraries, or credential/integration registries is
configuration and belongs in the gear foldout (`section: "settings"`) or at
`/settings/admin/<app>`.

The Decision 1 exception carries over unchanged and is the one that matters
here: configuration that is genuinely *operational domain data* — larpingapp's
per-game rules, pipelinq's per-synchronisation options — stays in the main
navigation and is renamed so it does not claim the platform meaning. The
distinction is whether an ordinary user of the app works in it daily. A payroll
administrator opens a CAO table to answer a question about an employee; an
administrator opens an integration registry to change how the instance is wired.
The first is domain data, the second is configuration.

**Why this is here and not in ADR-097.** ADR-097 governs how many top-level
entries an app has; this clause governs what a top-level entry may *be*, which
is a settings-placement question. Splitting them the other way would leave a
reader of this ADR believing Decision 1 already covered it — it did not, and six
apps are the evidence.

### 6. Migration is ratcheted, and the nc-vue change ships behind a WARN first

Gate 63 (`hydra-gate-settings-surface`) validates changed manifests +
`menu-layout.json`, diff-scoped per ADR-020:

- **HARD FAIL** — a `type: "settings"` page whose id or title is a bare
  "Settings"/"AppSettings" (the platform-meaning claim in Decision 1).
- **HARD FAIL** — a `settingsSection` entry, or any `section: "settings"` menu
  entry, labelled "Settings" (Decision 4).
- **HARD FAIL** — a manifest declaring `adminSettings[]` (removed surface).
- **WARN** — an app shipping a `type: "settings"` page while also registering a
  `lib/Settings/*Admin.php` section (the duplicate home; WARN until the app
  migrates, then the app's page is deleted and the WARN goes away by itself).
- **WARN** — an app with neither a `lib/Settings/*Admin.php` section nor a
  documented reason (catches `hrmq` and `planix`).
- **WARN, promoting to HARD FAIL once the fleet baseline is clear** — a
  main-menu top-level entry that is a configuration surface (Decision 5).
  Deliberately WARN first: this one is a judgement about what an entry
  *contains*, and a judgement call that blocks a PR on the day it ships is a
  judgement call that gets argued with rather than applied. The six known
  violations are named in Decision 5; each closes by relocating the entry, and
  the WARN goes away by itself.

The `CnAppNav` change lands on the nc-vue **`feat/vue-3` branch / `vue3`
dist-tag** with gate 63 at WARN for one release, so all 21 apps get the link-out
without a flag day.

Naming the line matters here. nc-vue carries **two lineages**, and the `beta`
line (`1.0.0-beta.228`) ships to **nobody** — every fleet app pins the vue3 line
(`2.1.0-vue3.16`/`.17` on openconnector, openbuild, openregister, hermiq).
Landing a fleet-wide navigation rule on `beta` would deliver it to zero apps
while looking shipped.

## Consequences

- Configuration has exactly one address per app: `/settings/admin/<app>`,
  authorized by the platform. "Where do I configure this?" stops being a
  per-app question.
- **12 in-app settings pages are deleted**, along with their routes, their
  controllers' settings actions where unshared, and whatever bespoke
  authorization each had. Deleting a surface deletes its defect class; ADR-076
  already listed the settings plane as the fleet's most copy-forked subsystem.
- `cnOpenAdminSettings` leaves the navigation. This is a **breaking change to a
  documented nc-vue API** — justified only because the scan shows zero
  consumers. If a consumer appears during migration, it migrates to a
  `lib/Settings/*Admin.php` section; the API does not come back.
- **Between Step 1 and Step 2 the organisation credential broker has no UI
  entry point.** It has none today either — this ADR does not regress it, but
  it does not fix it, and Step 2 is the fix. Any app that needs org credentials
  before Step 2 lands must be prioritised in that follow-up rather than given a
  private workaround.
- The link-out lands in **all 21 apps** at once via nc-vue, which is the point —
  an IA rule enforced per-app is an IA rule that drifts. It also means one
  nc-vue regression reaches the whole fleet, which is why it ships behind a
  WARN release.
- Apps gain an `isAdmin` signal in the navigation for the first time. It is
  narrowly scoped to this one link on purpose. Any future use as an
  authorization input is a violation of Decision 3.
- larpingapp `GameSettings` and pipelinq `SyncSettings` need renaming rather
  than deleting — the migration is not uniformly "delete the page", and
  reviewers must check which kind they are looking at.

## Related

- [ADR-110](adr-110-app-navigation-contract.md) — App navigation contract. Makes
  the auto-prepended Admin settings link the **only** deep link permitted in the
  navigation, and forbids apps declaring their own copy of it. A 2026-08-26 audit
  found two apps (dossiq `AdminSettingsLink`, shillinq `GeneralSettings`) still
  hand-rolling an entry to `/settings/admin/<appId>`, duplicating the shell's and
  missing its `isAdmin` gating. Every other cross-app link moves out of the
  navigation into that ADR's `integrations` section.
