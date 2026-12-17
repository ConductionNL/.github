---
name: an-app-id-rename-orphans-per-user-preferences
description: "Renaming a Nextcloud app's <id> silently reverts every per-user preference to its default — no error, no log — because oc_preferences is namespaced by app id"
metadata:
  node_type: memory
  type: reference
  originSessionId: 46226890-e14f-4d0a-b1e4-6959beebbddd
  modified: 2026-08-22T06:10:38.671Z
  hub: hub_blast-radius
  visibility: public
---

# An app-id rename silently reverts every per-user preference

Found 2026-08-22 in the `planix` → `planninq` pilot (planninq#336), the first app to take the fleet rename all the way through its `<id>`.

**The trap.** Nextcloud namespaces BOTH stores by app id: `IAppConfig` → `oc_appconfig.appid`, and `IConfig`'s user values → `oc_preferences.appid`. There is no in-place app-id upgrade — the new id is simply a different app — so renaming `<id>` makes every previously stored value unreachable. It is easy to remember the appconfig half (learniq's `MigrateAppConfigKeys` did) and forget the per-user half.

**Why it is invisible.** Reads carry a default: `getUserValue($uid, APP_ID, 'notify_due_reminder', 'true')`. After the rename the lookup misses and returns `'true'` — so a user who explicitly turned the reminders OFF starts receiving them again. Nothing throws, nothing logs, no test fails. The preference just quietly reverts. 🔑**a default-valued read turns missing data into wrong behaviour, not into an error.**

**Ordering matters too.** A reconcile/repair step that asks `getUsersForUserValue(APP_ID, …)` runs against the NEW id, so it sees an empty set until the preferences have been copied. The copy step must be ordered before it.

**The recipe** (both steps registered under BOTH `<install>` and `<post-migration>` — `<install>` is the path a real deployment takes, since NC discovers a different app):
1. `MigrateAppConfigKeys` — enumerate `IAppConfig::getKeys(OLD_ID)`, skip reserved (`enabled`, `installed_version`, `types`).
2. `MigrateUserPreferences` — `IConfig` has no "list every key for every user", so enumerate by `getUsersForUserValue(OLD_ID, key, value)` over each known key's possible values; keep the key list in a constant that new preferences must be added to.
3. Both: idempotent, never overwrite a newer value, never delete the old rows, log-and-continue rather than abort the install.

**Deliberately NOT renamed:** the OpenRegister register slug, its `tablePrefix` and `folder`. Renaming the slug orphans every stored object (OR's `ImportHandler` matches by slug and would create a duplicate empty register). It is an internal identifier no user sees — leave it on the old value and comment why.

**Still unmigrated after all that:** pre-rename `oc_activity` rows (`app`/`type` carry the old id, so the app's own Activity filter cannot see them) and OR-managed file folders.

Related: [[a-config-key-no-component-reads-is-a-comment]] · [[english-code-and-portaliq-owns-message-box]] (a property or value rename is a data migration) · the fleet roster in [[fleet-iq-renaming]].
