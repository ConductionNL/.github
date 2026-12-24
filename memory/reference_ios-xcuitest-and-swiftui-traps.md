---
name: ios-xcuitest-and-swiftui-traps
description: "iOS simulator/XCUITest traps met building keepiq's SwiftUI app: the system Save Password prompt, lazily built Form rows, an app-wide tap gesture eating taps, no app group in unsigned builds, focus in sliding sheets"
metadata:
  type: reference
  node_type: memory
  hub: hub_patterns-tests-and-e2e
  harvested_from: 2c62981c-3408-4da8-8128-fafbfe6f8bdd.md
  visibility: public
---

keepiq iOS app, Oct 2026, XCUITests on a macOS GitHub runner against a replay server.

- **"Save Password?" prompt.** iOS offers to store the app's own master password, app password and PINs in iCloud Keychain, and covers buttons. `.oneTimeCode` content type stopped it on unlock fields but NOT after saving the item form. What worked (#1184, WWDC 2018 session 204: iOS reads username/password fields as they leave the screen): empty the secret fields after a successful save, wait 200 ms, then leave. Fields stay `SecureField`, VoiceOver unchanged. Tests also answer the prompt in SpringBoard if it appears.
- **SwiftUI `Form` builds rows lazily**: a Save button below the fold does not exist for XCUITest until scrolled; swipe until it exists.
- **`simultaneousGesture(TapGesture())` on the root view** (to reset an idle timer) swallowed Form button taps on iOS 18; restart the timer from actions instead.
- **A circular `ProgressView` ignores its value** (rendered a spinner for a TOTP countdown); use a Gauge.
- **Unsigned simulator builds have no app group container**: files meant for the AutoFill extension were silently not written, while the debug label counted the in-memory index. Count what is on disk.
- **Typing into a field in a sheet that is still sliding in** loses the keystrokes: tap until the field has keyboard focus, assert focus, then type.
- **Debugging**: Playwright's ffmpeg could not decode the XCTest video; XCTest writes its UI steps (`t = ... Tap ...`) to the job log, and xcresult blobs are zstd and can be decoded for element labels.
- Nextcloud Login Flow v2 hands back a poll URL without `/index.php`; a replay that only matched `/index.php/login/v2/poll` answered 401.

Related: [[xcode-accessibility-audit-contrast-can-flag-passing-pixels]] [[a-merge-of-a-per-class-test-runner-can-drop-a-test-class]] [[keepiq-browser-extension-and-mobile-apps]]
