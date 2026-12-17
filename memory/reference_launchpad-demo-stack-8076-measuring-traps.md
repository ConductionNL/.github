---
name: launchpad-demo-stack-8076-measuring-traps
description: "On the :8076 demo stack an occ upgrade of launchpad creates a 'default'-group dashboard, en_GB users get launchpad in the browser's language, thematiq forces the dialog frame, and compdiff needs the presence POST for edit mode and cannot right-click"
metadata:
  node_type: memory
  type: reference
  hub: dev-environment
  originSessionId: f8924ac5-b8db-4ba0-acb8-fa9ba5141373
  modified: 2026-11-23T19:44:06.949Z
  visibility: public
---

Found 23 Nov 2026 by lane allpix-lp (pixel pass over all launchpad boards on http://localhost:8076).

1. **`occ upgrade` of launchpad creates a `default`-group dashboard "Dashboard"** (a repair step). First-visit users (`nieuw`, board LpEersteKeer) then see it instead of the empty page, and it shows in every More menu. Delete it after each upgrade, inside RUN.lock: `curl -u admin:admin -H 'OCS-APIRequest: true' -X DELETE .../apps/launchpad/api/dashboards/group/default/<uuid>` (find the uuid with `select uuid from oc_launchpad_dashboards where group_id='default'`).
2. **A user with lang `en_GB` gets launchpad in the browser's language**: launchpad ships `en` but no `en_GB` catalogue, and compdiff runs Chrome with `--lang=nl-NL`, so the admin pages measured Dutch. Set `lang en`, `locale en_GB` (done for beheer and nieuw).
3. **thematiq sets `.modal-container` border-radius and `box-shadow: none` with `!important`**: a dialog frame the boards draw (12px corner, drop shadow) is a thematiq matter, not one for the app. thematiq's button rules carry `:not(.cn-look-board *)`, so a tab strip drawn as words can opt out with the class `cn-look-board` (launchpad #1662).
4. **compdiff cannot right-click**: launchpad's widget context menu (Visibility rules, board LpZichtbaarheid) cannot be measured read-only.
5. **Edit mode needs the presence POST**: without it launchpad says "You cannot edit this dashboard". Use `compdiff --read-post /apps/launchpad/api/dashboards/*/presence`.

**How to apply:** read this before measuring or deploying launchpad on :8076; after any deploy that runs `occ upgrade`, check for the default-group dashboard.

Related: [[occ-upgrade-on-a-mounted-clone-can-wipe-src]]
