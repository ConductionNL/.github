---
name: launchpad-app-id
description: LaunchPad app id was renamed mydash→launchpad (2026-06-23, full rebrand); publishing now = NEW App Store listing + new cert + throttle slot (accepted tradeoff)
metadata:
  node_type: memory
  type: project
  originSessionId: 6922df16-52d5-4fdb-92e2-a4ba713fa5fb
  hub: hub_blast-radius
  visibility: public
---

DECISION (2026-06-23, SUPERSEDES the "keep id=mydash" decision below): the user chose a **full rename to `launchpad`** — info.xml `<id>launchpad</id>`, namespace `OCA\LaunchPad`, DB tables `oc_launchpad_*`, routes/commands/openspec all `launchpad`, version bumped to `1.0.5-unstable.11`. Done on branch `feat/widget-library-consumption`, commit `160d4bac`; **merged to `development` via PR #111** (merge commit `46b79651`, 302 files, 0 mydash remaining). A racing parallel rename (PR #109, partial 54-file references-only, no version bump / Repair fix) was **closed as superseded** by #111. (At commit time Codeberg git-HTTP was 504-ing for ~hours even on read handshakes while the API stayed 200; it recovered next day and the push/merge went through.)

**Live dev-env DB migration that the rename required** (the code rename alone left the app 500ing): renamed `oc_mydash_*`→`oc_launchpad_*` tables/indexes/sequences; dropped a duplicate empty `oc_launchpad_*` schema that a broken half-rename had created (the REAL data — 2 dashboards, 60 widget_placements, 34 dash-versions — was in the `oc_mydash_*` set); repointed `oc_appconfig.appid` + `oc_migrations.app` mydash→launchpad; renamed the **OpenRegister register** (`oc_openregister_registers` id=338) slug/title `mydash`→`launchpad` (the manifest endpoint resolves its register by slug → 500 until renamed); and renamed `oc_launchpad_dashboard_versions`→`oc_launchpad_dash_versions` to match the mapper/migration (pre-existing name drift). Also fixed a Repair-step typo `launchpad_metadata_values`→`meta_values`. Verified live: manifest 200, app renders as "LaunchPad", Sendent logo + all widgets load, zero mydash refs anywhere. `docker exec -i` (NOT bare exec) is required to feed psql a heredoc.

**App Store consequence of choosing id=launchpad (the tradeoff the user accepted):** publishing will now be a NEW-app registration (fresh listing + new signing cert + the NC App Store new-app throttle, ~4-6h 429 window — the same wall doriath hit). The store listing was historically registered as `mydash` (`1.0.1-beta.1` live) with a cert issued for `mydash`; that path is now abandoned. See [[codeberg-beta-channel-semrel]].

---
PRIOR DECISION (2026-06-06, now superseded) — kept for context: the app had KEPT App Store **`id=mydash`** specifically to publish as an UPDATE (cert matches, no throttle). Display `<name>` could be "LaunchPad" without affecting publishing — only `<id>` + caller `app-name` mattered. The earlier launchpad-id attempt failed because it triggered new-app registration → 429 throttle. The 2026-06-23 decision knowingly reverses this and takes the throttle cost.
