---
name: openregister-import-requires-manage-on-the-register
description: "OpenRegister import (list and campaign import) requires the manage action on the register, which also allows changing its schemas; adding manage to the register block makes it the baseline for every rule-less schema"
metadata:
  type: reference
  node_type: memory
  hub: or-gotchas
  harvested_from: 726ab783-c245-417f-a019-4e0b46e189f6.md
  harvest_run: 2026-11-30-0900
  visibility: public
---

30 Sep 2026, larpinq lane 5: game masters could not import because larpinq's register had no `authorization.manage` rule.
- `manage` also lets that group change the register's schemas, so it grants more than import. No import-only permission exists in OpenRegister.
- Adding `manage` to the register block turns it into the baseline for every schema without its own rules; any action missing from it is refused. On larpinq that would have locked read/write on eight schemas for all but admins.
- Ruben (decisions 25 and 27, 30 Sep-1 Oct 2026): first give every rule-less schema explicit rules (read for authenticated, create/update/delete for gamemasters), then add `manage: [gamemasters]` (larpinq #793).

**How to apply:** list schemas without their own authorization block before touching the register block.

Related: [[declaring-read-only-authorization-denies-writes]], [[or-empty-authorization-block-is-open-omission-closes]]
