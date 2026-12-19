---
name: an-openregister-schema-patch-empties-fields-it-does-not-name
description: "PATCH /apps/openregister/api/schemas/{id} with only {authorization} also emptied the schema's 'required' list (ticket, lead on cloud, 18 Dec 2026); restoring required is a 'breaking' change that needs acknowledgeBreaking:true. Always send required (and diff against a backup) with a schema PATCH"
metadata:
  type: reference
  hub: or-gotchas
  visibility: public
---

18 Dec 2026, cloud.conduction.nl, OpenRegister 2.2.0-beta.3: a `PATCH /index.php/apps/openregister/api/schemas/68` with body `{"authorization": {...}}` returned 200 and changed the authorization, but it also set `required` to `[]` (ticket lost `ticketType`, `title`; lead lost `title`, `pipeline`). The PATCH treats an omitted `required` as empty.

Restoring it with `{"authorization": ..., "required": [...]}` answered **409 "Schema change classified breaking; acknowledgeBreaking required"** (adding required fields is breaking, with a list of recent callers). Adding `"acknowledgeBreaking": true` restored it.

**How to apply:** before any schema PATCH, save the schema (`GET /api/schemas/{id}`), send `required` along with the field you change, and diff the result against the backup (every key except authorization/updated/version). Related: [[or-gotchas]].
