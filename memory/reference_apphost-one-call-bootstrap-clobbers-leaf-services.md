---
name: apphost-one-call-bootstrap-clobbers-leaf-services
description: "AppHost Bootstrap::register() also registers SERVICES, so an app shipping its own SettingsService gets a TypeError — hand-rolled controller aliasing is correct, not debt"
metadata:
  node_type: memory
  type: reference
  originSessionId: 3dd900b7-657d-4118-8eb5-12fc4ba1151f
  modified: 2026-08-21T23:19:26.883Z
  hub: hub_blast-radius
  visibility: public
---

# `Bootstrap::register()` is not a drop-in for every AppHost adopter

**2026-08-21, planix.** I "modernised" planix's hand-rolled AppHost wiring into the canonical
one-call `\OCA\OpenRegister\AppHost\Bootstrap::register()`. Every settings request then returned 500:

```
TypeError: OCA\Planix\Controller\SettingsController::__construct():
Argument #2 ($settingsService) must be of type OCA\Planix\Service\SettingsService,
OCA\OpenRegister\AppHost\Service\AppHostSettingsService given
```

**Why:** `Bootstrap::register()` calls `registerControllers()` **and `registerServices()`**. Controllers
are protected — `aliasControllerUnlessLeafDefinesIt` keeps a leaf's own class — but **services are
not**: `Service\SettingsService` is aliased to the engine's `AppHostSettingsService` unconditionally.
An app that ships its own `SettingsService` (planix does: per-user due-reminder logic) then hands its
own `SettingsController` the engine class.

**So:** planix's per-controller `registerService()` closures are the *only* shape that works there.
They are deliberate, documented in the file, and NOT debt. The same closures also keep OR
un-autoloaded at bootstrap (the `class_exists()`-in-`register()` trap the file warns about one
function above — load order decides the answer).

🔑 **A "canonical" refactor is a behaviour change until proven otherwise. Read what the helper does
to EVERY collaborator, not just the one you're migrating.**

🔑 **The gate was right that something was unusual and wrong about what to do — I changed the app to
please the checker and broke production behaviour.** The fix belonged in the gate's detector
(.github#545: adoption has two legitimate spellings). See [[a-gate-that-supplies-the-condition-it-tests]].

## Symptom → cause shortcuts
- planix UI shows **"OpenRegister is required"** ⇒ the frontend's `settingsStore.hasOpenRegisters`
  is false, usually because `/api/settings` is 500 — look at the DI container, not at OR being absent.
- Container revalidates PHP every **60 s** (`opcache.revalidate_freq=60`, `validate_timestamps=On`);
  a revert is not visible immediately, and `php -r opcache_reset()` on the CLI touches a DIFFERENT
  opcache than the web SAPI. Wait, or restart the container.
