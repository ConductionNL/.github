---
name: develop-on-main-with-stable-version-branches
description: "Ruben 2026-11-09: from 08:00 Amsterdam that day Conduction develops on main with Nextcloud-style stableX.Y version branches; development and beta are locked then deleted after 30 days; pilot openregister first"
metadata:
  node_type: memory
  type: feedback
  hub: hub_release-and-branch-protection
  visibility: public
---

Ruben, 2026-11-09 05:20Z, after all SIG work lands on development by 08:00 Amsterdam: "from this day foreward we will be developing on main instead of development and work with a version branche stratagy like nextcloud". Decisions via AskUserQuestion the same morning (all recommended options):
- **Rollout:** pilot openregister today, then the other apps in batches.
- **Branches:** `stableX.Y` per app minor (like nextcloud/calendar), cut when the line reaches RC; RCs, finals and patches only from there; fixes land on main first and go down by a backport bot (`/backport to stableX.Y`), never merged upward.
- **Betas:** `vX.Y.0-beta.N` from main until the fork, uploaded as normal pre-releases (`nightly: false`); a push to main makes only a GitHub prerelease. No App Store nightly channel.
- **Old branches:** `development` and `beta` locked at cutover, last commit tagged, deleted after 30 days.

Defaults taken (Ruben did not object): version committed in info.xml and tag must match; two supported stable lines; `--admin` allowed on main, never on stable*; nextcloud-vue gets its own plan (npm).

**Why:** Nextcloud's own model; also fixes SIG's "which branch is the system of record" (main was ~10,000 commits behind development).
**How to apply:** new PRs target main once an app has cut over (check the app, it moves per app); before cutover cut the first stableX.Y from the last stable tag and fold beta-only commits into development. Research: `~/memcap-work/branching/RESEARCH.md`. Supersedes the dev→beta→main flow and "always `--base development`" per app as it cuts over.

Cutover decisions 2026-11-09 05:50Z (openregister pilot): first stable branch is cut from the commit behind the current App Store beta (there was no stable store release); the shared-workflow change (.github#921) may be merged by Claude after local checks; `stable*` rulesets allow a bypass for org admins only; cutover runs right after the merge window, stopping at the first red check. ADR-122 draft: hydra#779.

Related: [[local-verify-then-admin-merge]], [[push-to-development-regularly]]

**Pilot prep, 2026-11-09 06:30Z (read-only measurements):**

- Runbook: `~/memcap-work/branching/PILOT-openregister.md`.
- Opt-in workflow support: ConductionNL/.github#921 (draft). It adds `branch-model: main`, `backport.yml` and the fleet-apps.json `main-branch` list. ADR-122 draft: hydra#779.
- Traps found:
  - openregister `main` had NO protection at all. Org ruleset 14128365 covers only claude-plugins.
  - The App Store served NO stable openregister release, only `2.1.46-beta.…` as nightly.
  - Pushing to `main` fires the caller's `stable` job. Disable `release.yml` before fast-forwarding.
  - Lock rulesets need EMPTY bypass actors, because the cloud integrator merges with an org-admin token.

**2026-11-18:** the nightly fleet drift sweep now dispatches `main` for apps in fleet-apps.json `main-branch` and `development` for the rest (.github#949). Before that it measured openregister's locked `development`. 🔑 When an app cuts over, adding it to `main-branch` is what moves its nightly run; nothing else does.

**2026-12-09: thematiq and launchpad cut over** (Ruben's order; decisions via AskUserQuestion). Apps on main now: openregister, thematiq, launchpad (fleet-apps.json `main-branch`, .github#1037).
- thematiq: switch PR #3215 (merge commit), `stable1.2` from `v1.2.28-beta.20261124154415`, stable callers #3216, main opens `1.3.0-dev.0`. launchpad: #3948, `stable1.1` from `v1.1.38`, #3949, main opens `1.2.0-dev.0`.
- Lock rulesets thematiq 29080394, launchpad 29080587 (no bypass, "delete after 2027-01-08"); main rulesets copied from openregister 26834230 (thematiq 29080487, launchpad 29080632). Archive tags `archive/{development,beta}-2026-12-09`.
- Other developers' PRs were RETARGETED to main with a comment (Ruben chose this over comment-only).
- 🔑 Traps: (1) a direct `git push` of the fast-forward to main is REFUSED by the existing `main and stable` ruleset; land it as a PR with a MERGE commit, admin-merged by API. (2) launchpad's main held a dependabot squash (#3001) of an OLD development snapshot, so a merge conflicts in dozens of files: `git merge -s ours origin/main` on the switch branch (development is the system of record). (3) A stable branch cut from an old tag cannot take main's code-quality.yml (it needs scripts the old tree lacks): edit only its branch triggers. (4) `additional-apps` and clone steps that fetch openregister at `development` now read a locked branch: point them at `main`.
- openregister's own development/beta lock says "delete after 2026-12-09"; both branches still existed on 9 Dec: no deletion routine ran.

**2026-12-11: pipelinq and dossiq cut over** (Ruben). Apps on main: openregister, thematiq, launchpad, pipelinq, dossiq (.github#1040). pipelinq#4976 (stable0.5 from v0.5.14, main 0.6.0-dev.0), dossiq#9536 (stable0.4 from v0.4.77-beta, main 0.5.0-dev.0); locks pipelinq 29260416, dossiq 29260507 (delete after 2027-01-10). The edits are scripted in `~/branching-work/adr122.py <repo> <version|->` (release.yml jobs rebuilt from the unstable job's `with:`, triggers to main/stable*, sync-to-beta and branch-policy removed, backport added, dependabot target dropped, version bump); run it on the dev-tip branch for main and with `-` on the stable branch. APP-LANE.md on the state branch lists the main-branch apps at the top.

**2026-12-12: versioniq, keepiq, larpinq, planninq, buildiq cut over** (lane cutover-1; .github#1043). Switch PRs versioniq#1009, keepiq#2125, larpinq#1293, planninq#1572, buildiq#2352; stable1.6/v1.6.7, stable0.3/v0.3.12, stable0.3/v0.3.0, stable0.1/v0.1.4, stable0.7/v0.7.0. Locks "delete after 2027-01-11". Logs, PR bodies and the retarget script in `~/memcap-work/branching/log-1212/`.
- 🔑 Traps: (1) `adr122.py` only rewrites the trigger spellings the first apps used; versioniq/planninq/buildiq had `[main, master, development, beta]`, push lists with `feature/**`, spec-validation, the PR lint check, and keepiq ~14 sub-product workflows. `log-1212/triggers.py <workflows-dir>` rewrites the rest; always `grep -n 'development\|beta' .github/workflows/*` after both. (2) A main with commits outside development may be a PORT of development's own fix (versioniq #653 = #612): compare, then `-s ours`. (3) An old stable tag can predate the app rename (planninq v0.1.4 is `<id>planix</id>`, separate release-beta/release-stable callers): give it main's release.yml with the tree's own app-name. (4) A tag-less minor (planninq 0.2) makes "stable from last tag" and "main opens info.xml's minor+1" skip a line; flag it. (5) The sandboxed shell has its own /tmp: write PR bodies under `~`.

**2026-12-12 batch 2: hermiq, learniq, shillinq, stackiq, humaniq** (.github#1044; switch PRs hermiq#2326, learniq#3305, shillinq#3796, stackiq#2628, humaniq#1497). Only decidiq, filinq, integriq, nextcloud-app-template, opencatalogi and portaliq are left on development. `log-1212/lock.sh <app>` tags, locks, compares with ls-remote and only then pushes the tags (safe on busy repos); `log-1212/land.sh` commits and lands the switch and stable PRs. 🔑 Traps: (1) a release workflow's bump PR (`release/vX-unstable...`, stackiq#2607) sits on development and gets retargeted like any PR; it must be closed, never merged into main. (2) An app with no stable or beta tag at all (humaniq) gets no stable branch; main still opens minor+1 because Nextcloud will not downgrade from the installed unstable builds. (3) Some trees list triggers as YAML block lists (`- beta`/`- development`), which neither script catches.

**2026-12-12 batch 3: opencatalogi, integriq, filinq, portaliq, decidiq; the whole swept fleet is on main** (.github#1045; only nextcloud-app-template remains on development). planninq got `stable0.2` from `archive/development-2026-12-12` (#1589, Ruben's choice); stable0.1 is history, never released from. Cross-app fetches at development pointed at main in 11 repos (openregister#15283 also fixes two CI seed clones and `tools/sig/fleet_checkout.sh`); .github#1046 makes fleet-shared-dep-bump clone and target main for main-branch apps. 🔑 Traps: (1) `adr122.py`'s release.yml trigger rewrite is exact-text and silently misses when a comment sits between `push:` and `workflow_dispatch:` (opencatalogi, integriq, filinq, portaliq, decidiq): the jobs get rebuilt but push keeps `[main, beta, development]` and dispatch gets no inputs. Run `log-1212/release_on.py` and check with `log-1212/verify.sh`. triggers.py must never touch release.yml (it turned that push list into `'stable*'`, which would fire unstable releases on stable branches; now excluded). (2) Unstable release bump PRs (`release/vX-unstable…`) and `sync/` PRs on development are NOT retargeted: retargeting makes a wrong version or the beta tree mergeable into main. (3) A real main merge can be right: opencatalogi's main held its own v2.1.64 release and CodeQL hotfix, which merged cleanly apart from the version fields. (4) Cross-app refs use old repo names (`ConductionNL/planix`, `openconnector.git`): `log-1212/refs.py` takes aliases.

**Cutting a beta on main, step by step** (17 Dec 2026, thematiq 1.3.0-beta.4, cost 25 min): publishing a GitHub prerelease `vX.Y.Z-beta.N` on a plain main commit FAILS in "Calculate version": the tagged commit's `appinfo/info.xml` must already say `X.Y.Z-beta.N`. Order: (1) branch `release/vX.Y.Z-beta.N` from main, bump `<version>` in info.xml AND `"version"` in openapi.json, PR, merge (`--admin` on main); (2) `gh release create vX.Y.Z-beta.N --target <full merge sha> --prerelease` (a short sha is refused as target_commitish); if a wrong tag was published, `gh release delete --cleanup-tag` first. The App Store then took about 3 h 15 min before its platform listing showed the beta (uploaded 06:35Z, listed 08:51Z; beta.3 took 1 h 40 min), so cut a beta well before a deadline. cloud.conduction.nl updated in seconds afterwards via the appstore OCS POST ([[updating-apps-on-cloud-conduction-nl]]).

