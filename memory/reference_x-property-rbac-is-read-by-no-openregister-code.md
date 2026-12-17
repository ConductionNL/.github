---
name: x-property-rbac-is-read-by-no-openregister-code
description: "x-property-rbac on an OpenRegister schema is a decoy: no code reads it (openregister#4064); scope rules must go in the enforced authorization conditional-match grammar"
metadata:
  type: reference
  node_type: memory
  hub: or-gotchas
  harvested_from: c16bbb9a-fbd5-4a4c-8e6d-f8e40d55819f.md
  harvest_run: 2026-10-19-0900
  visibility: public
---

Found in learniq round 1, 2026-09-26: a grep of openregister `lib/` finds no reader of `x-property-rbac`, so any property-level rule written there is silently unenforced. Issue openregister#4064.

Put scope rules in the enforced `authorization[action]` conditional-match grammar instead. Working examples from learniq #916:
- own group: `$in` against `$user.groups`, matched on Cohort `ncGroupId`;
- care team: `$contains` against `$userId`, on DossierNote `careTeamUserIds`.

Caveat: list queries did not resolve `$user.groups` under `$in`, so prefer `$contains` where possible.

**How to apply:** when reviewing a schema, treat any `x-property-rbac` block as "no rule" and check the `authorization` block.
