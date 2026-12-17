---
name: an-empty-state-that-means-not-configured
description: "Three widgets said 'no items / no events' when the truth was 'nothing is configured' or 'this cannot be shown here' — zero results AND zero failures is the signature"
metadata:
  type: reference
  node_type: memory
  hub: hub_patterns-openregister-and-ui
  visibility: public
---

Found in one afternoon building a LaunchPad dashboard (2026-09-10/11). Each read
as "you have nothing" to a user who had plenty.

| Widget | Said | Truth | Signal that was available |
|---|---|---|---|
| `CnCalendarWidget` | "No events in the next 14 days" | no calendar selected; the host skips the fetch when `internalCalendars` is `[]`, and that is the registry's **defaultContent** | `content.internalCalendars` / `externalIcsUrls` both empty arrays |
| `CnNcWidgetWidget` → Tasks app | "No items available" | an `IWidget`-only provider (`itemApiVersions: []`) can never serve items without a native callback | the widget is **absent** from `widget-items` (`data: []`), vs present with `items: []` |
| "Important mail" widget | "No items available" | only surfaces classifier-important mail | use `mail-unread` |

🔑 The signature is **zero results AND zero failures**. A real empty list and
an unconfigured source return the same count; they differ in SHAPE (absent key,
empty config), and the component usually has that shape in hand. Fixed in
nextcloud-vue #1074 and #1082. Related: a success response that writes nothing
[[every-defect-i-hit-today-reported-success]]; the LaunchPad settings PUT took
`allowUserDash` while GET returned `allowUserDashboards`, so a round-trip wrote
nothing and answered `{"status":"ok"}` (launchpad #605).
