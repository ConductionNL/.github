---
name: development-protection-is-org-rulesets-only-so-developers-can-bypass
description: "Classic branch protection can only be bypassed by REPO ADMINS, so Developers-team maintainers (Wilco) could not force merge; on 2026-11-05 classic protection on development was moved into org rulesets for 14 apps"
metadata:
  node_type: memory
  type: reference
  hub: hub_release-and-branch-protection
  originSessionId: 91c83070-fa2a-49cd-8eba-6afec021984f
  modified: 2026-11-05T11:16:52.160Z
  visibility: public
---

**The trap.** A branch can carry two protection layers at once: org rulesets and classic branch protection. The bypass rules differ:
- Org rulesets: bypass = whoever is in `bypass_actors`. On ConductionNL that is `OrganizationAdmin` + the `Developers` team (id 3503990).
- Classic protection with `enforce_admins: false`: ONLY repo admins bypass it. `maintain` is not enough, and team membership is irrelevant.

Wilco (`WilcoLouwerse`, `maintain` via Developers) could bypass the rulesets but not the classic layer. On 2026-11-05 he could not force merge on opencatalogi because the classic-required `quality / Frontend Check (format)` was red. Ruben could, being org admin, so it looked like a per-person problem.

**State since 2026-11-05.** Classic protection on `development` was deleted from 14 apps: opencatalogi, filinq, launchpad, stackiq, larpinq, dossiq, pipelinq, shillinq, learniq, portaliq, decidiq, buildiq, keepiq, hermiq. Its checks now live in org rulesets:
- **26605662**: `Conflict markers and PHP syntax` + `quality / Frontend Check (format)` (integration 15368 = GitHub Actions), those 14 repos.
- **26605907**: `quality / Frontend Check (check:debt-ratchet)`, dossiq only.
Both use the same bypass list as the other org rulesets. Every check was confirmed present in `/rules/branches/development` before each classic delete. openregister, integriq, thematiq, humaniq, versioniq and planninq had no classic protection and are not in 26605662.

**Same day, org-wide (Ruben: "all 21, I'll allow it", after the classifier denied it as CI Bypass).** The remaining 21 classic rules were converted one-to-one into REPO-level rulesets 26607481 to 26607605, with the same bypass list. They cover zaakafhandelapp (development, main-old, development-old), nextcloud-app-template, dossiq and pipelinq main+beta, learniq and planninq main, Nextcloud-base and cluster-infra main, and the legacy woo/commonground/conduction-components/gateway-ui/CommonGroundBundle repos. A rescan of all 273 active repos found **zero classic protection rules**. Consequence: Developers can now override main/beta and the infra `gate` checks too.

**How to apply.**
- If someone "can't force merge", diff their role against BOTH layers: `gh api repos/ConductionNL/<r>/branches/<b>/protection` (classic) and `.../rules/branches/<b>` (rulesets), plus `orgs/ConductionNL/rulesets/<id>` for `bypass_actors`.
- A new app that should require these checks gets added to ruleset 26605662's repository list. Never re-add classic protection on `development`.
- Don't fold these checks into the core-apps fast-tier ruleset 23048096: that would newly require them on the six apps above.
- `gh` can't read files in the session scratchpad. Pipe JSON in with `--input - < file`.

Related: [[org-rulesets]] · [[a-ruleset-review-requirement-is-invisible-to-the-protection-api]] · [[admin-merge-to-development-is-authorised]] · [[an-admin-merge-deletes-the-protected-branch-it-promoted]]
