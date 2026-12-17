---
name: intelligence-db-app-tagging-is-wrong-in-both-directions
description: "Per-app counts in the intelligence DB (competitor rows by app_slug) do not measure research coverage: noise is tagged in, real competitors are tagged out or under retired slugs (Sep 2026)"
metadata:
  type: reference
  node_type: memory
  hub: hub_patterns-research-and-reasoning
  harvested_from: 726ab783-c245-417f-a019-4e0b46e189f6.md
  harvest_run: 2026-11-30-0900
  visibility: public
---

25-26 Sep 2026: the filesystem said 17 of 21 apps were cold, the DB said 15 were warm; learniq was called cold while `briefs/scholiq-context.md` held 52 competitors and 407 features. Research also lives in `briefs/`, `context/<app>_*_context.md`, topic folders (`raadsinformatie/`, `hrm/`) and under retired slugs (scholiq, docudesk, openconnector, openwoo, larpingapp, mydash).

Measured in wave 1:
- openregister: its 17 tagged rows all belonged to Workspace 365; 3,439 of 4,231 features were release-note lines.
- decidiq: 0 rows tagged; 5,624 real rows had NULL tags; one 5-row boilerplate block sat on 142 competitors.
- shillinq: 1,112 tagged rows were mostly one 14-line template; `canonical_features` held zero demand.
- opencatalogi: none of its 79 linked competitors is a Woo platform; the real ones sit under `openwoo`.
- integriq: all 76 `openconnector` rows were booking-app noise.

**How to apply:** query by competitor, not `app_slug`, and grep every old name; drop release-note and boilerplate rows; check each cited feature id against its own competitor.

Related: [[an-intelligence-db-competitor-feature-row-is-not-a-citation]]
