---
name: nextcloud-vue-package-json-version-is-not-the-released-version
description: "nextcloud-vue's package.json reads 2.0.5 on BOTH development and main while npm serves 3.4.0, because semantic-release tags without committing the bump — so reading package.json to judge which branch is current says the opposite of the truth"
metadata:
  node_type: memory
  type: reference
  originSessionId: f737b107-b14a-4455-8b30-9acb0adae439
  modified: 2026-09-19T14:46:28.511Z
  hub: hub_release-and-branch-protection
  visibility: public
---

**2026-09-19.** `@conduction/nextcloud-vue`'s `package.json` `version` field is
**not** the released version and is **not** a signal of which branch is current.

Measured today, all four at once:

| Source | Says |
|---|---|
| `origin/development:package.json` | `2.0.5` |
| `origin/main:package.json` | `2.0.5` |
| newest git tag | `v3.4.0` (tagged 2026-09-19) |
| what buildiq actually installs | `3.4.0` |

semantic-release tags and publishes without committing the version bump back to
the branch, so the field has sat at `2.0.5` while the 3.x line shipped.

## Why this bites

It reads as evidence that the checkout is a stale 2.x line, which is the exact
wrong conclusion. I hit this while looking for where to base a schema change:
local `development` showed `2.0.5` against an app depending on `^3.2.0`, and I
concluded `development` was abandoned and `main` carried 3.x. **Both halves were
wrong.** Basing the PR on that read would have targeted the wrong branch, and
`branch-protection` would have rejected it (see
[[nextcloud-vue-uses-beta-branch]]).

The decisive check is the **content**, never the version field. `origin/development`
and `origin/main` had byte-identical `$defs/widgetEntry` (both carrying `roles`
and `visibleWhen`), and `main`'s HEAD was itself a merge *from* `development`
(PR #1228, same day). `development` was current all along.

## How to apply

- 🔑 To judge whether a branch is current, **diff the file you care about against
  the installed package**, do not read `package.json`:
  `git show origin/<branch>:src/<path> | diff - <app>/node_modules/@conduction/nextcloud-vue/src/<path>`
- To learn what is actually published: `npm view @conduction/nextcloud-vue version`,
  or the git tags. Never the branch's `package.json`.
- To learn what an app actually runs: its `package-lock.json`, not its range.
  See [[merging-nextcloud-vue-to-development-does-not-release-it]].
- Verify a release carries your change by UNPACKING it, per
  [[a-newer-version-number-is-not-evidence-the-fix-is-in-it]].
