---
name: exapp-sidecar-ruleset
description: valtimo / openzaak / opentalk / openklant — repo-level rulesets were blocking admin bypass; deleted 2026-05-23, now match fleet (org-level only). Admin-merge works.
metadata:
  node_type: memory
  type: reference
  originSessionId: 391fe514-64fc-494a-881f-b82287e5fadd
  hub: hub_release-and-branch-protection
  visibility: public
---

The four ExApp sidecar wrappers — `valtimo`, `openzaak`, `opentalk`,
`openklant` — used to carry **3 repo-level rulesets each**
(Beta / Development / Main, created 2026-02-06) that duplicated the
org-level rulesets but with **empty `bypass_actors`**. That blocked
`gh pr merge --admin` despite the org-level rulesets allowing
`OrganizationAdmin` bypass.

**Fixed 2026-05-23**: deleted all 12 repo-level rulesets via
`gh api -X DELETE repos/ConductionNL/{repo}/rulesets/{id}`. After
deletion, only the org-level rulesets remain — admin bypass now
works on all 4 sidecars, matching the rest of the fleet.

Side-effect on `main`: review count went 1 → 2 (org-level standard).
Admin bypass still works.

**How to apply:**

- Admin-merge on these 4 sidecars now behaves the same as the rest
  of the fleet — no special handling required.
- If the same pattern (legacy repo-level rulesets duplicating org
  rulesets without bypass) is suspected on another repo, inspect
  with `gh api repos/ConductionNL/{repo}/rulesets` and look for
  entries with `source_type: "Repository"`. Org-level entries are
  `source_type: "Organization"`.

**Origin:** discovered 2026-05-21 during autonomous backlog sweep,
fixed 2026-05-23 after user instruction "the apps extra should
follow the same rules as our other app's so the admin bypass should
work". `.github#94` resolved.
