---
name: apphost-bootstrap-load-order-kills-listeners
description: "Unguarded OpenRegister AppHost Bootstrap::register in an app's Application::register aborts on load order, silently killing ALL event listeners registered after it — doriath's audit trail recorded ZERO dispatched events"
metadata:
  node_type: memory
  type: reference
  originSessionId: 306cf0bc-8c74-4b7d-bbdd-b6dec4a1dd32
  hub: or-gotchas
  visibility: public
---

# AppHost Bootstrap load-order = silent listener wipeout (fleet defect class)

**Found 2026-07-18 during doriath rotation-expiry-policies live verify.**

NC loads/registers apps alphabetically → any AppHost-adopting app that sorts before `openregister` (doriath, docudesk, larpingapp, mydash…, NOT openbuild which guards) hits `Bootstrap::register()` while `OCA\OpenRegister\AppHost\Bootstrap` is not yet autoloadable. The `\Error` aborts the WHOLE `register()` — NC logs `Error during app service registration: Class ... not found` at level 4 and continues. **Every `registerEventListener` after that line silently never runs.**

Observed blast radius in doriath (all landed + "verified" changes):
- AuditListener never registered → services dispatching `AuditEvent` via `dispatchTyped` wrote **zero** audit rows ever (share.granted, team_folder.*, attachment.*, secret.version_restored, rotation.*). Only services calling `AuditService::record()` directly (SecretService & co.) were audited. Suite-migration/user-deleted listeners equally dead.
- Related: deploys that never bump `<version>` never process `info.xml` `<background-jobs>` — the instance had **ZERO doriath jobs** in `oc_jobs` (no prune, no CA renewal, no audit purge). Bump version + `occ upgrade` registered all six.

**Fix pattern (doriath GH PR #78):** in `Application::register()` — (1) if `class_exists(Bootstrap::class)` is false, `include_once __DIR__.'/../../../openregister/vendor/autoload.php'` (sibling custom_apps checkout maps OCA\OpenRegister\*); (2) wrap `Bootstrap::register()` in `try/catch (\Throwable)` so the app's own registrations ALWAYS run.

**Verification lesson:** "listener registered in Application.php" proves nothing — dispatch a real event live and SELECT the side-effect row. `grep 'Error during app service registration' nextcloud.log` is the instant fleet-wide smoke test. 🔑 Audit other AppHost adopters for the same unguarded call. [[orphaned-capability-defect-class]] [[or-entity-missing-hydrate-silent-dataloss]]
