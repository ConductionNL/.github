---
name: kotlin-native-renames-symbols-in-the-swift-header
description: "Kotlin/Native exports to Swift under changed names (nested classes as Outer.Inner, a top-level newX as doNewX); check every Swift reference against the generated header in one pass instead of one CI compile per name"
metadata:
  type: reference
  node_type: memory
  hub: hub_build-deps-e2e
  harvested_from: 2c62981c-3408-4da8-8128-fafbfe6f8bdd.md
  visibility: public
---

Found 2026-10-04 on keepiq #1160 (KMP shared core, SwiftUI app, no Mac locally so every Swift compile happened in CI):

- A nested sealed subclass `UnlockGate.Blocked` is exported as `UnlockGate.Blocked`, not `UnlockGateBlocked` (`cannot find type 'UnlockGateBlocked'`).
- A top-level function `newKeepiqClient` in `KeepiqClient.kt` is exported as `KeepiqClientKt.doNewKeepiqClient(...)`: Objective-C reserves the `new` prefix for ownership, so Kotlin prefixes `do`.
- Suspend functions arrive as completion-handler methods that Swift calls with async/await.

Each wrong name cost a full macOS CI round. What worked: the iOS job uploads the generated Objective-C header of the shared framework as an artifact (`keepiq-shared-header`), and every Kotlin symbol the Swift code uses was checked against it at once. Also make the plain build job compile the Swift app, not only the shared framework, so a Swift error shows before the slow e2e job.

Related: [[keepiq-browser-extension-and-mobile-apps]]
