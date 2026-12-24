---
name: iconfig-getappvalue-returns-sensitive-app-config-still-encrypted
description: "Nextcloud's legacy IConfig::getAppValue returns an app config value stored as sensitive without decrypting it; read it with IAppConfig::getValueString, or every HMAC check compares against ciphertext (portaliq signing secret, 401 in six apps, Oct 2026)"
metadata:
  type: reference
  node_type: memory
  hub: hub_platform
  harvested_from: 47dfbae6-4ab7-4e69-8834-7d260b08c51c.md
  harvest_run: 2026-10-26-0903
  visibility: public
---

Found 14 Oct 2026 in the Zuiddrecht live round: every portal action that reached another app (ask a question, file a Woo request, the task list) failed with 401.

- portaliq stores `jwt_signing_secret` with `setValueString(..., lazy: false, sensitive: true)` (`lib/Repair/InitializeSettings.php`).
- The legacy `IConfig::getAppValue()` path (`lib/private/AppConfig.php` around line 1483 in NC 35.0.1) returns the stored value as is. The typed read decrypts values that start with `$AppConfigEncryption$`.
- So pipelinq, shillinq, filinq, dossiq, learniq and openregister compared HMACs against ciphertext. opencatalogi already used `IAppConfig::getValueString` and worked, which made the bug look app-specific.
- Fix pattern (pipelinq #2470, shillinq #1983, filinq #1416, dossiq #3882, learniq #1897, openregister #4608): `IAppConfig::getValueString('<app>', '<key>', '', lazy: false)` matching the writer's lazy flag. A non-lazy read does not see a lazy key; `lazy: true` finds both. The petstore reference app was fixed too so new apps stop copying it.

**How to apply:** any cross-app or own read of a secret-like app value must use `IAppConfig` typed getters; grep for `getAppValue` on keys that are written as sensitive.

Related: [[or-system-operation-context]]
