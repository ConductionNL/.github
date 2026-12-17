---
name: android-autofill-service-traps-that-offer-nothing
description: "Two Android AutofillService traps that make the service silently offer nothing: SaveInfo's NEVER button style throws below Android 11, and an opaque unlock activity makes Android expire the fill response"
metadata:
  type: reference
  node_type: memory
  hub: hub_platform
  harvested_from: 2c62981c-3408-4da8-8128-fafbfe6f8bdd.md
  visibility: public
---

Both found by keepiq's CI emulator runs (#1164, Oct 2026); in both the user sees no suggestion and no error.

1. **`SaveInfo.setNegativeAction(NEGATIVE_BUTTON_STYLE_NEVER, ...)` exists only from Android 11 (API 30).** On Android 9 every fill request threw `IllegalArgumentException: Invalid style: 2`, so "Unlock Keepiq" never appeared on API 28 while API 34 was green. Fix: add the Never button on API 30+ only; below that the system shows "Not now" and the never-save list is managed in app settings.
2. **An opaque authentication activity expires the response.** Once unlock got slower (opening the encrypted store and syncing first), the opaque unlock screen covered the requesting form long enough that its fields went invisible; logcat: "Set the response has expired", and the dataset returned ~9 s later was never filled. Fix: a translucent theme for the autofill unlock activity so the form stays visible.

Also seen: an emulator e2e "unlock never finished in 60 s" on API 28 was the server's two-factor `unlockBlocked` policy, not a slow device; read the unlock gate before blaming speed.

Related: [[an-android-test-apk-always-sees-the-app-it-instruments]] [[keepiq-browser-extension-and-mobile-apps]]
