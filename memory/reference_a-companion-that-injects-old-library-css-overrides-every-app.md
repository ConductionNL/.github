---
name: a-companion-that-injects-old-library-css-overrides-every-app
description: "13 Oct 2026: hermiq's companion injects its own 921 KB copy of nextcloud-vue CSS (built from 2.57.3) on EVERY Nextcloud page; its stale `!important` rules beat newer library fixes in every app with the same scoped hash"
metadata:
  node_type: memory
  type: reference
  originSessionId: e7f5038b-4a0d-433d-b9dd-e4a887517d1d
  modified: 2026-10-13T13:27:44.570Z
  hub: hub_ui-layer-traps
  visibility: public
---

On 13 Oct 2026 a merged nextcloud-vue fix (#1529, the list-footer bleed inside a tab) was in the npm package AND in pipelinq's bundle, yet the live lead page still showed the 4px overshoot. Cause, found by lane L7 reading computed styles on :8080: two rules with the SAME scoped selector (`.cn-object-list-widget__add[data-v-da58f8e2]`) set `margin: auto -16px -16px !important`. One came from `custom_apps/hermiq/css/companion.css` (921 KB, built 4 Oct from hermiq's node_modules nextcloud-vue 2.57.3, 231 `!important`s), which hermiq loads on every page; the other was an inline `<style>` with the same content. Scoped hashes are equal across apps for the same library version of a component, so one app's stale copy overrides every other app.

Two wrong turns first: the lane blamed the npm package ("2.81.0 lacks #1529") from a bad grep; `npm view <pkg>@<v> gitHead` against the tag, plus a grep in the installed `dist/*.css`, disproved it in a minute.

**Why:** a library fix that is merged, released and bundled can still lose in the browser to another app's injected copy of an older library build.

**How to apply:** when a merged library CSS fix does not show live, read the computed style's winning rule and its source file before blaming the package or the release; check what other apps inject on every page (hermiq companion). Related: [[the-instrument-answers-about-something-adjacent]], [[hub_ui-layer-traps]].

**Sequel 14-15 Oct 2026.** hermiq loaded two old copies, not one: the companion stylesheet and a 12 MB agent script that imported the whole library and injected another 2.5 MB of its CSS inline on every page. hermiq #1158 fenced the companion styles into its own panel and made the script import one component: hermiq's share of every page went from 14.0 MB to 2.4 MB, and the #1529 list-footer fix finally won live. The wider cause: about eight apps loaded a full copy of the library CSS on other apps' pages, so any older one could override newer fixes. Ruben chose "Version-tagged + one copy": nextcloud-vue #1569 (in 2.82.0) puts the library styling on a page once, the newest version wins, and component styles from different versions cannot touch each other. Apps get it by bumping the library. Removing hermiq's copy also exposed launchpad, which had never imported the library CSS itself (see every-app-entry-point-must-import-the-library-css-and-translations).

**Other app CSS that leaked into every board page (Oct 2026), all found by compdiff:**
- thematiq's Zuiddrecht theme set every table cell to 14px with an id selector that beat nc-vue's 15px title cell (fixed thematiq #1406, 26 Oct).
- The Calendar app forces its own textarea padding onto every Nextcloud page; nc-vue's board look overrides it (24t2f).
- humaniq framed and padded every board-look page via `:global(.x) .y` (humaniq #702, see [[scoped-global-with-descendant-compiles-to-the-global-alone]]); about 200 of r33's 614 items.
- **hermiq follow-up:** hermiq moved from nc-vue 2.65.0 to 2.156.0 (hermiq #1184, 28 Oct). The companion then broke its size limit: the chat input always loaded the file picker (now lazy in nc-vue 24t2i) and the stylesheet nearly doubled; hermiq's build now keeps only the style rules the companion uses (1.84 MB to 71 KB, zero pixel difference).
When one offset shows on every board of an app, look for a foreign global rule before building per-board fixes.
