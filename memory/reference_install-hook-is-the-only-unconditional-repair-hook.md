---
name: install-hook-is-the-only-unconditional-repair-hook
description: "NC skips BOTH pre- and post-migration repair steps on a first install; <install> is the only unconditional hook. 6 of 16 core apps declare no <install> at all, so their InitializeSettings register import is DEAD on every fresh instance. Verified in NC source 2026-08-12."
metadata:
  node_type: memory
  type: reference
  originSessionId: d9e7a3e6-8f7c-40da-8dda-fa5cf8460afe
  modified: 2026-08-12T20:22:45.883Z
  hub: or-gotchas
  visibility: public
---

🔴🔥🔥 **On a FIRST install Nextcloud runs neither `<pre-migration>` nor
`<post-migration>`. `<install>` is the only unconditional hook.**

Verified directly in NC source (`lib/private/Installer.php`,
`installAppLastSteps()`), not from memory:

```php
$previousVersion = $this->config->getAppValue($info['id'], 'installed_version', '');
if ($previousVersion !== '') { executeRepairSteps(…, 'pre-migration'); }
$ms->migrate('latest', $previousVersion === '');     // schema-only on first install
if ($previousVersion !== '') { executeRepairSteps(…, 'post-migration'); }
…
executeRepairSteps($info['id'], $info['repair-steps']['install']);   // UNCONDITIONAL
```

The UPGRADE path is a different function — `AppManager::upgradeApp()` (≈:1064)
runs pre/post-migration and **does NOT run `install`**.

🔑 **So an app needs BOTH hooks carrying the SAME step list**, and the steps must
be idempotent:
- `<install>` → fresh installs
- `<post-migration>` → upgrades

**The only legitimate asymmetry is a one-way data migration** (`Migrate*`,
`Remove*Legacy*`): on a fresh install there are no legacy rows, so
post-migration-only is correct. openregister's lone "drift"
(`MigrateNotificationSubscriptionsToUserConfig`) is correct for this reason —
⚠️ don't "fix" it. A `Seed*`/`Import*`/`Initialize*` step in only one hook IS a bug.

## ✅ FIXED 2026-08-12 — and the survey below was WRONG when written

⚠️🔥🔥 **The "6 apps" figure came from the STALE main checkout, not
`development`.** Measured against `origin/development`, only **4** apps were
genuinely missing `<install>`: opencatalogi, softwarecatalog, procest, pipelinq.
**openconnector, shillinq and launchpad were already fixed** — openconnector's
and shillinq's blocks even document this same `Installer` mechanism and the exact
HTTP 500s it caused. 🔑 **Survey the tree you intend to change (`git show
origin/development:appinfo/info.xml`), never the working checkout.**

**Shipped:** opencatalogi#862 · softwarecatalog#496 · pipelinq#812 · procest#824
(13 seed steps). Rule applied: only baseline-CREATING steps go in `<install>`;
`Migrate*`/`Rename*`/`Backfill*`/`Fold*`/`LinkInFlight*`/cross-app `Ingest*` stay
upgrade-only so they never run against an empty database. Each candidate was
verified from its own docblock, not from its name — the name heuristic wrongly
promoted `NormaliseCtiPhoneNumbers`, `FoldIntoOrder`, `LinkInFlight*`.
⚠️ XSD sequence is `pre-migration, post-migration, live-migration, install,
uninstall` — `<install>` goes AFTER `</post-migration>`; verified with lxml plus a
control confirming the schema rejects it placed earlier.

⏳ **Left alone deliberately:** shillinq has `<install>` with only
`InitializeSettings`; `InitializeBbvAdministration` + the three `Load*Seeds` steps
sit outside it, and its comment shows that was an explicit author decision. Ask
before overriding.

## Fleet state as first (mis)measured, 2026-08-12 — kept for the lesson

**No `<install>` at all — every repair step dead on a fresh instance:**
`opencatalogi` (1) · `openconnector` (6) · `softwarecatalog` (3) · **`procest` (18
steps, 12 seed-shaped)** · `pipelinq` (12) · `shillinq` (16).
🔴 **`InitializeSettings` — the step that imports the app's register — is dead on
fresh install in ALL SIX.** pipelinq's even cites
`openregister-integration/spec.md#requirement-auto-configuration-on-install-repair-step`;
the spec says "on install", the wiring never fires on install.

**Real inverted bug:** `launchpad` has `SeedRolePermissions` under `<install>`
ONLY → an existing instance upgrading never gets role permissions seeded.

**Correct (identical lists):** larpingapp · scholiq · portaliq · doriath.
**Benign migration-only drift:** openregister · decidesk · openbuild · hermiq.
⚠️ `nldesign` info.xml is at `nldesign/nldesign/appinfo/info.xml` (nested);
`zaakafhandelapp` had none at the expected path.

**Not yet fixed** — needs a per-repo PR each. Survey by parsing
`<repair-steps>` from each `appinfo/info.xml` and diffing the two step lists.

🏁 Mitigated for RBAC groups specifically by openregister's `GroupReconcilerJob`
(PR #2449), which sweeps LIVE registers/schemas hourly instead of trusting any
leaf app's hook wiring — see [[or-declared-group-provisioning]].
The general problem (every other seed/import step) is untouched.
