---
name: an-org-ruleset-context-is-required-on-every-repo-it-targets
description: "An org ruleset has one repository condition, so a status context added to it becomes required on every targeted repo, including repos whose workflow never emits it; org rulesets also silently drop a description"
metadata:
  type: reference
  node_type: memory
  hub: hub_release-and-branch-protection
  harvested_from: 726ab783-c245-417f-a019-4e0b46e189f6.md
  harvest_run: 2026-11-30-0900
  visibility: public
---

12 Sep 2026: a lane added the fast checks to org ruleset 23048096 (all 21 core apps). `Frontend Check (format)` could not go in: humaniq, versioniq and planninq ship no `format` script, so that leg never reports and requiring it would deadlock every PR into those repos.

- Resolution: fleet-wide contexts (`Vue Quality (eslint)`, `(stylelint)`) in the ruleset; `format` on per-repo protection for the 18 apps that have the script; later a separate ruleset (26605662) scoped to the repos that produce `format`.
- Org rulesets have no description field: a `PUT` carrying one returns 200 and drops it, so a warning like "never require a matrix job" must live in the workflow file.

**How to apply:** before adding a context to a ruleset, check every targeted repo emits that exact context name on docs-only, PHP-only and frontend-only PRs. Change rulesets through the granular sub-resource, not a whole-object `PUT`, and capture state before and after.

Related: [[development-protection-is-org-rulesets-only-so-developers-can-bypass]]
