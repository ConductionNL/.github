---
name: keepiq-browser-extension-and-mobile-apps
description: "keepiq browser extension (keepiq/browser-extension) and native iOS/Android apps (keepiq/mobile, KMP core): built and merged 2-8 Oct 2026, Android preview APKs released, what still waits on Ruben"
metadata:
  type: project
  node_type: memory
  hub: hub_programmes
  harvested_from: 2c62981c-3408-4da8-8128-fafbfe6f8bdd.md
  visibility: public
---

Ledger: `~/memcap-work/kq-gaps/STATE.md` (passkeys before it: `~/memcap-work/passkeys/STATE.md`). Lane worktrees under `~/memcap-work/kq-ext/<lane>` from the clone `~/memcap-work/passkeys/keepiq`; check script `~/memcap-work/kq-ext/check.sh <lane> [base] [body]` (SKIP_STRICT/SKIP_VITEST).

**Browser extension** lives in `keepiq/browser-extension/` (vanilla JS, esbuild, MV3). The separate repo `ConductionNL/keepiq-extension` was a WXT/React skeleton; Ruben chose to build in keepiq, its specs were copied to `openspec/references/keepiq-extension/` with a 163-row `mapping.md` (#1003), then Ruben deleted the repo. Gaps built in #1050-#1094 and #1117-#1124, docs #1128, specs archived #1130, screenshots/videos via `browser-extension/capture/` (#1149, #1152).

**Mobile apps** (Ruben's choices, about 2026-10-03): Kotlin Multiplatform shared core, SwiftUI and Compose, code in `keepiq/mobile/`, iOS 17 and Android 9 (passkeys from Android 14), App Store + Play + F-Droid. Spec `clients-mobile-apps` (#1140); parity row clients-10 reversed from decided-no to building. Android runs in CI emulators (API 34 and 28) against a compose keepiq; iOS on a macOS runner against a replay server (`mobile/e2e/server.mjs`). Merged: #1154 #1155 #1159 #1160 #1163 #1164 #1166 #1169 #1170 #1179 #1181 #1183 #1184. Releases `mobile-v0.1.0-preview.1` and `.2` (tag `mobile-v*-preview.*` triggers `mobile-preview.yml`).

- Preview signing key exists ONLY in GitHub secrets `KEEPIQ_PREVIEW_KEYSTORE_B64`, `_PASSWORD`, `_KEY_ALIAS` (keepiq-preview), `_KEY_PASSWORD`; local copy shredded. Its SHA-256 fingerprint is in `docs/mobile/using.md`. Lose the secret and testers must reinstall. Play and F-Droid get their own key later.
- `QUERY_ALL_PACKAGES` is proven needed for app autofill (see [[an-android-test-apk-always-sees-the-app-it-instruments]]); the Play listing needs a declaration, F-Droid accepts it.

Waiting on Ruben (2026-10-08): Apple developer account + app ids (iOS not installable, Safari extension blocked the same way), Play/F-Droid accounts, store texts review (`mobile/fastlane/metadata/android/`), F-Droid `fdroiddata` MR text (show him first), extension store listings #1040, keepiq #1177 to main (Dependabot alerts), manual phone checks (biometrics, real-browser passkey ceremony).

**Why / How to apply:** resume from the ledger; never merge on a green mobile job without reading the test classes by name in the log ([[a-merge-of-a-per-class-test-runner-can-drop-a-test-class]]); lanes build only in CI because local Gradle/emulators OOM WSL ([[parallel-npm-builds-oom-kill-wsl]]).

Related: [[a-fake-sender-constant-hides-the-shape-the-real-browser-sends]] [[occ-token-delete-is-not-seen-by-apache]] [[xcode-accessibility-audit-contrast-can-flag-passing-pixels]] [[a-live-control-can-pass-on-a-cached-bundle]] [[kotlin-native-renames-symbols-in-the-swift-header]] [[ios-xcuitest-and-swiftui-traps]] [[android-autofill-service-traps-that-offer-nothing]]
