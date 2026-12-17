---
name: an-apps-own-widget-on-a-card-surface-draws-bare-unless-its-registry-entry-asks-for-the-card
description: "A consumer-registry widget placed in a detail side column or a tab stack renders without card or title; nextcloud-vue #1748 makes the titled card opt-in with chrome: 'card' because wrapping by default doubled 20 existing placements."
metadata:
  type: reference
  node_type: memory
  hub: hub_platform
  harvested_from: e7f5038b-4a0d-433d-b9dd-e4a887517d1d.md
  harvest_run: 2026-11-23-0900
  visibility: public
---

- Symptom: dossiq's case-location-map, CasePlanPanel and case-work-instruction showed as loose text on the case page.
- Default wrapping was rejected after a scan (audit script L25/audit/card_surface.py): 20 app placements sit on card surfaces (pipelinq 10, portaliq 10, dossiq 0); most already draw their own card (sectionWidget card:true, ProductSupplyWidget), so a default wrap would double them.
- Current rule: register `{ component, chrome: 'card' }`; without it nothing changes. Grid cells (`inGridCell`) and bare chrome stay unchanged. No schema change.
**How to apply:** when an app pane looks bare on a detail page, add `chrome: 'card'` to its registry entry rather than wrapping it yourself.
