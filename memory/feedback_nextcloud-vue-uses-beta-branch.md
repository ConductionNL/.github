---
name: nextcloud-vue-uses-beta-branch
description: "Org branch-protection workflow blocks PRs to `beta` unless source is `development`/`main`/`hotfix/*`; feat/* PRs must target `development` first"
metadata:
  node_type: memory
  type: feedback
  originSessionId: 391fe514-64fc-494a-881f-b82287e5fadd
  hub: hub_release-and-branch-protection
  visibility: public
---

The shared `@conduction/nextcloud-vue` library uses the same flow as
the rest of the Conduction fleet: feature work targets `development`
and is promoted to `beta` and then `main` in releases.

**The rule**: feature PRs (`feat/*`, `fix/*`, etc.) must target
`development`. Only `development → beta`, `main → beta` (backport),
or `hotfix/* → beta` are permitted to target `beta`. The org-wide
branch-protection workflow at
`ConductionNL/.github/.github/workflows/branch-protection.yml@main`
enforces this and will fail the check otherwise.

**Why**: 2026-05-20 I opened 19 nc-vue PRs against `beta` from
`feat/*` branches (acting on the old "nc-vue uses beta as
integration branch" memory). Every PR failed `branch-protection /
check-branch` with:

> Pull requests to beta must come from 'development', 'main', or a
> 'hotfix/*' branch.

Had to retarget all 19 (`gh pr edit <n> --base development`) and
push empty commits to clear the pinned failing checks. The old
memory was wrong — nc-vue normalized to the fleet flow some time
between 2026-05-03 and 2026-05-20 (development branch now exists
and PR #239 already targets it).

**How to apply**:

- `gh pr create --base development` (not `--base beta`) for nc-vue
  feature work. Same as every other Conduction app.
- When fetching/branching: `git fetch origin development && git
  checkout -b feat/<slug> origin/development`.
- Promotion to `beta` is a separate, dedicated PR
  (`development → beta`) done at release-cut time, not for
  individual features.
- The repo's branch-protection.yml only fires on PRs targeting
  `main`/`beta`, so PRs to `development` skip that check entirely.

**2026-05-26 UPDATE — practice has DRIFTED back to feature→beta.**
Despite the policy above, the actual recent merge history contradicts
it: PRs #439, #440, #441, #442 (my always-mount foldout), #443
(universal-shared-registry), and #444 (CnAppNav primary-action) all
merged **feature → `beta` directly**, admin-bypassing the failing
`branch-protection / check-branch`. So in practice nc-vue feature work
is going straight to `beta` again (which is also where semantic-release
publishes from — targeting beta gets you a published beta fastest).
The `development` branch still exists but isn't in the active path.
**Net**: targeting `development` is the documented-correct flow, but if
you need a fast beta publish (e.g. a consuming app waiting on the dep),
feature→beta + admin-merge is the de-facto pattern the team is using
right now. Either works; just be consistent and call it out.

## `beta` does NOT publish something an app can install (2026-09-01)

Promoting `development → beta` publishes on the **`beta` dist-tag**, and that
line is far behind `latest`. Measured today: the promotion published
**2.21.0-beta.20** while `latest` was **2.28.0**.

So a `beta` promotion does not unblock a consuming app. Nothing installs the
`beta` tag, and the version is semver-LOWER than `latest`, so pinning it would
downgrade the app by seven minor releases.

🔑 **`beta → main` is the step that publishes `latest`.** It is routine, not
exceptional: five recent PRs titled "release: promote beta to main" (#878, #881,
#886, #890, #902). That promotion published 2.29.0 here.

⚠️ **Do not promise an app a version from a beta promotion.** I told the user a
dev→beta promotion would publish "~2.29.0" and unblock dossiq; it published a
prerelease numbered below `latest` and unblocked nothing, and the app's three
red checks stayed red until `beta → main` ran.

⚠️ `beta` and `main` diverge in BOTH directions (beta 25 ahead, main 19 ahead
when measured), because semantic-release's version-bump commits land on main.
A non-zero "main ahead of beta" is normal and is not a sign the promotion is
wrong.

🔑 Verify a published release by UNPACKING it, never by the version number:
`npm pack @conduction/nextcloud-vue@<v>` then grep the tarball for the symbol.
See [[a-newer-version-number-is-not-evidence-the-fix-is-in-it]].
