---
name: fleet-main-and-stable-rulesets
description: "Since 20 Nov 2026 every fleet app has a repo-level ruleset on main and stable* (no force push, no deletion, PR with 0 approvals, stale reviews dismissed, bypass in pull_request mode); before that 15 of 19 apps had NO protection on main"
metadata:
  type: reference
  node_type: memory
  hub: hub_release-and-branch-protection
  visibility: public
---

**State on 2026-11-20** (supply-chain hardening pass, Ruben approved):

- Before: only dossiq (26607495), pipelinq (26607509), learniq (26607516) and planninq (26607522) had a repo-level ruleset on `main`. The other 15 apps had **no protection on main at all** (`/rules/branches/main` returned `[]`). No org ruleset targets main.
- Now: every app has a repo-level ruleset on `main` + `refs/heads/stable*` + `refs/heads/stable*/**` (`*` does not cross `/`, so `stable/1.0.9` needs the `/**` form): deletion, non_fast_forward, pull_request with **0 approvals** and `dismiss_stale_reviews_on_push: true`. New ids 27715522 to 27715562 (the four apps above got a separate stable-only ruleset).
- learniq keeps 1 approval and now has `require_last_push_approval`. dossiq/pipelinq keep their required checks (`PHP Quality`, `Frontend Quality`, `Branch Policy Check`).
- All bypass actors (OrganizationAdmin, developers team 3503990) on these rulesets moved from `always` to `pull_request`: nobody pushes straight to main any more, admins still merge PRs past the rules.
- Release bumps are unaffected: the shared release.yml pushes `release/vX` and auto-merges a PR into main, which a 0-approval PR rule allows.
- Snapshots: `~/sig-lanes/fleet-scorecard/rulesets/{before,after}`.

**Also learned that day:**
- The Common Ground checker's gitleaks and OWASP counts match the **development** tree, not main. Its OWASP heuristic is reproduced by running `fork/main:src/lib/checkers/owaspSecureCoding.ts` from `~/cgc/CommonGroundChecker` (runner `~/sig-lanes/fleet-scorecard/tools/owasp/run.ts`, `node --experimental-strip-types`).
- hydra `diff-check.sh` needs `HYDRA_GATES_HOME=<ConductionNL/.github clone>/hydra-gates`, otherwise gates ERROR. It reports whole-repo gate findings as NEW even on a config-only diff; check the files the finding names.
- `scorecard.yml` is on development in all 19 apps (11 to 17 Nov) but on main in none, and it only runs on push to main, so no public Scorecard exists until the next release.

**How to apply:** read `/rules/branches/main` before assuming main is protected; edit only `source_type: Repository` rulesets, never the org ones.

Related: [[org-rulesets]] · [[development-protection-is-org-rulesets-only-so-developers-can-bypass]] · [[the-checker-floor-and-where-it-is-enforced]]
