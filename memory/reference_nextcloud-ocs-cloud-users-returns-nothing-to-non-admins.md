---
name: nextcloud-ocs-cloud-users-returns-nothing-to-non-admins
description: "Nextcloud's /ocs/v2.php/cloud/users returns an empty list to anyone who is not an admin or subadmin, so a member picker built on it finds nobody for ordinary users and every admin-run test passes"
metadata:
  type: reference
  node_type: memory
  hub: hub_platform
  harvested_from: 726ab783-c245-417f-a019-4e0b46e189f6.md
  harvest_run: 2026-11-30-0900
  visibility: public
---

26 Sep 2026, planninq parity reading: `src/components/MemberSearch.vue:124` searches members through `/ocs/v2.php/cloud/users`. The server limits that list to admins and subadmins (`apps/provisioning_api/lib/Controller/UsersController.php:118-136`); a plain user gets an empty result, not an error. Filed as planninq#653. Found by reading code, not live.

**How to apply:** when reviewing a people picker, check its endpoint and test it as a non-admin. Use a user-search endpoint meant for ordinary users (sharee/autocomplete APIs; check the server source first).

Related: [[orphaned-capability-defect-class]]
