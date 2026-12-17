---
name: a-dashboard-widget-id-is-a-frozen-identifier
description: "Nextcloud's Dashboard stores each user's layout by widget id, so renaming a widget id in an app-id sweep silently removes the widget from every user's dashboard; pin it with a test"
metadata:
  type: reference
  node_type: memory
  hub: hub_blast-radius
  harvested_from: 726ab783-c245-417f-a019-4e0b46e189f6.md
  harvest_run: 2026-11-30-0900
  visibility: public
---

The stackiq rename sweep (#708) changed `softwarecatalog_concept_organisaties_widget` to `stackiq_concept_organisaties_widget` in `lib/Dashboard/ConceptOrganisatiesWidget.php::getId()`. A FROZEN comment sat right above it and the sweep rewrote that comment too.

- The id lives in two places: PHP `getId()` and JS `OCA.Dashboard.register()`; both must keep the old id.
- Fix 8 Oct 2026: stackiq #1261 (decision 90) restored the old id and added `tests/Unit/Dashboard/ConceptOrganisatiesWidgetTest.php` pinning it in PHP and the JS entry. A repair step rewriting stored layouts was rejected.

**How to apply:** in any app-id or slug rename, treat widget ids and other externally stored ids as frozen and pin them with a test; a FROZEN comment does not survive a sed sweep.

Related: [[an-app-id-rename-orphans-per-user-preferences]], [[the-app-id-channel-inventory]]
