---
name: conduction-nl-traffic-measurement-is-wired-through-two-switches
description: "www.conduction.nl page views are measured by portaliq on cloud.conduction.nl since 2026-09-22; it needs BOTH the site build variables and the portal's traffic.enabled, the slug ConductionNl is case-sensitive, and the report lives at /apps/portaliq/traffic."
metadata:
  type: project
  node_type: memory
  hub: hub_programmes
  harvested_from: 27101462-b364-425a-a41f-9e1dcf8f185e.md
  visibility: public
---

State on 2026-09-22 (built on [[fleet-web-analytics-programme]]):
- **Site switch:** repository variables on conduction-website, `PORTALIQ_TRAFFIC_ORIGIN=https://cloud.conduction.nl` and `PORTALIQ_TRAFFIC_PORTAL=ConductionNl`. Without them `@conduction/docusaurus-plugin-portaliq` emits no script. conduction-website#224 added a build guard that fails if config and output disagree in either direction.
- **Portal switch:** portal object `ConductionNl` (kind `site`, an OpenRegister object in register `portaliq`, schema `portal`) needs `traffic.enabled: true`; the gate is `($traffic['enabled'] ?? false) === true` in `TrafficConfigResolver`. The stored object had NO `traffic` key: the public `/api/content/site?portal=` response showed schema DEFAULTS, not stored settings. Write the whole object on PUT so a replace cannot drop fields.
- **Slug is case-sensitive:** `ConductionNl` 200, `conductionnl`/`ConductionNL` 404. Export/report used a lowercase-only regex and answered `missing-portal`; fixed in portaliq#647 (`[A-Za-z0-9]`).
- **Form invisible in the UI:** nc-vue `fieldsFromSchema` drops `type: object` props with no `widget`/`$ref`; portaliq#646 gave `traffic` `widget: "json"` (`authentication` has the same gap, left for Ruben as security-relevant).
- **Collector resolves by host, then falls back to slug with no domain check**, so any origin naming the slug is accepted (localhost included). Ruben 2026-09-22: make the fallback configurable, default true: `traffic.allowSlugFallback` (portaliq#663). Turning it off while the portal's `domains` is empty rejects EVERYTHING; fill `domains` first.
- **Ruben 2026-09-22: junk/404 views must not count but must be stored** (they point at broken links). The client already emits `page_not_found` when the DOM carries `data-portaliq-status="404"`; the site now renders it via a swizzle (conduction-website#231, see [[a-plugin-provided-theme-component-shadows-itself]]).
- **No form events could ever fire:** the client identifies a form by `data-portaliq-form`, `id`, `name` or `action` and bails when none exists; `EnquiryForm` rendered a bare `<form>`. #231 derives the id from the enquiry `source`.
- Report: `/apps/portaliq/traffic` (page views, sessions, visitors, top pages); export `GET /api/traffic/export?portal=ConductionNl`.
- Open for Ruben: `consentRequired` is `false` by schema default, never decided; `domains` still empty.

**Why:** Ruben asked whether cloud.conduction.nl measures and shows conduction.nl traffic and forms.
**How to apply:** before reading numbers, filter test hosts ([[e2e-against-a-build-that-ships-the-traffic-client-posts-real-page-views]]). Use the instance login from [[updating-apps-on-cloud-conduction-nl]]; never store the password in memory.

Related: [[fleet-web-analytics-programme]] [[ncvue-object-reference-form-fields]]
