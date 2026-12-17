---
name: ncvue-related-widget-note-and-tab-title-2026-07-12
description: "2026-07-12 — CnRelatedObjectsWidget: Add-footer notes never saved, and a lone tab duplicated the card title. Both fixed + live-verified; nc-vue PR #163 open."
metadata:
  node_type: memory
  type: project
  originSessionId: 6852ba40-298d-42fe-93cf-b0cde416470d
  hub: hub_programmes
  visibility: public
---

Reported from an OpenBuild cow detail page (`/apps/openbuild/builder/cowboy/cows/…`). Both bugs live in **one** component — `CnRelatedObjectsWidget` — because the "Notes" and "Files" cards are both `related` widgets scoped to a single group.

**1. Add-footer note was never saved.** `onAddNote` read the text via `new FormData(event.target).get('text')`, but **`NcActionInput`'s internal input carries no `name` attribute** (@nextcloud/vue 8.39.0) → `null` → empty message → `if (!message) return`. A completely silent no-op; the POST never fired. Fix: bind `:value`/`@update:value` to a `noteDraft` field (NcActionInput uses `useModelMigration('value','update:value')`) and read that, clearing it after success.

**2. Lone tab duplicated the title.** A "Files" card rendered a "Files" tab. Added `hideSingleTabTitle` (hide the strip when `visibleGroups.length === 1`) and `showTotalCount` (carry the count into a pill beside the title via `CnWidgetWrapper`'s existing `title-meta` slot). Both **default true**, both settable per widget in `CnRelatedObjectsWidgetForm`; legacy `content` without the keys reads as `true` (`!== false` mapping in `CnDetailPage`).

**The `→` submit arrow cannot become a `+`** — it's `NcTextField`'s trailing button, whose `trailingButtonIcon` only accepts `arrowRight` / `close` / `undo`, and `NcActionInput` doesn't expose the prop. User accepted keeping the arrow.

**Test-mock gap that let the bug ship:** `tests/__mocks__/nextcloud-vue.js` had **no `NcActionInput`** (the generic stub silently rendered as an unknown element), so the Add footer had zero real coverage. Added a stateful stub so the test drives the actual binding: type → submit → assert POST body.

**State: ✅ SHIPPED.** nc-vue #163 merged → `beta`, published as **beta.190** (tarball grepped for `noteDraft` before pinning — see the publish-race lesson). openbuild bumped in **PR #153**. Live-verified end to end: Files/Notes each show title + count pill, no tab strip, "Sweet cow" saved and survived reload.

⚠️ **Publishing gotcha:** build from a worktree whose `node_modules` is a **symlink** and rollup's `preserveModules` emits chunks mirroring the absolute path (`dist/esm/gate19-worktrees/…`). Run a real `npm ci` in the worktree before `npm publish`, and `ls dist/esm/` to check.

Fallout found while verifying (all closed): [[ncvue-chunked-esm-unconsumable]] (#164), [[openbuild-webpack-publicpath-custom-apps]] (landed upstream as openbuild #151), and [[ncvue-css-entry-sideeffects-drops-scoped-and-leaflet]] (#169 → fixed by #171) — the map's 33M-px container turned out to be nc-vue's whole compiled stylesheet going missing in npm consumers, not map code.
