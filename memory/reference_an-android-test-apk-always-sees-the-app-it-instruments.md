---
name: an-android-test-apk-always-sees-the-app-it-instruments
description: "Android package-visibility filtering never applies between a test APK and the app it instruments, so an autofill test passed without QUERY_ALL_PACKAGES; only a separate plain app proved the permission is needed"
metadata:
  type: reference
  node_type: memory
  hub: hub_tests-doubles-and-fixtures
  harvested_from: 2c62981c-3408-4da8-8128-fafbfe6f8bdd.md
  visibility: public
---

keepiq Android autofill (#1164, #1169, Oct 2026). Question: can the AutofillService drop `QUERY_ALL_PACKAGES` (Play restricts it)? `SystemAutofillTest` passed with the permission removed, which looked like proof it was not needed.

It was not proof: Android's `AppsFilterImpl` always lets a test APK and the app it instruments see each other, so the filled "other app" in that test was never filtered. The real test added a separate plain app (`:android:otherapp`) plus `PackageVisibilityTest`, with a control that the other app is hidden from Keepiq before the fill. Run 37290748291 with the permission removed: on API 34 the lookup during the fill was BLOCKED in the AppsFilter log and nothing was offered; API 28 has no filtering and filled. Permission restored (c8285967). A `<queries>` element cannot replace it because the requesting app can be any app. Passkeys do not need it (`CallingAppInfo` carries the caller's signing info).

**How to apply:** a visibility, permission or isolation test must use a subject that is not the test harness itself, plus a control showing the restriction is active.

Related: [[a-fake-sender-constant-hides-the-shape-the-real-browser-sends]] [[keepiq-browser-extension-and-mobile-apps]]
