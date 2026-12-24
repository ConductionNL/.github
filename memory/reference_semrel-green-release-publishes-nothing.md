---
name: semrel-green-release-publishes-nothing
description: "Two ways a semantic-release pipeline reports success while shipping nothing — branch missing from the workflow push trigger, and fixes bundled under a chore/refactor commit type"
metadata:
  node_type: memory
  type: reference
  originSessionId: ed6daf19-d045-46b0-b960-6a16988be8ce
  modified: 2026-07-28T16:54:32.241Z
  hub: hub_git-safety
  visibility: public
---

A **green Release run is not evidence that anything shipped**. Verify the artifact
moved (`npm view <pkg> dist-tags`), never the workflow status. Both failures below
hit `@conduction/nextcloud-vue` on 2026-07-28 and each looked completely green.

## Trap 1 — branch in `.releaserc.json` but NOT in the workflow `push` trigger

`.releaserc.json` had `{"name": "feat/vue-3", "channel": "vue3", "prerelease": "vue3"}`
while `.github/workflows/release.yml` still had `on: push: branches: [main, beta]`.

`.releaserc.json` decides **how** a release is versioned once the workflow runs. It
does not decide **when**. With the branch absent from the trigger the workflow never
fired, the config sat inert, and the package only ever shipped when someone
remembered to `workflow_dispatch` it by hand. Nothing errors; the config reads correct.

**Rule:** a branch added to `.releaserc.json` and not to the push trigger is a
release channel that silently never publishes. Keep the two lists in agreement.
Fixed in nextcloud-vue PR #553.

## Trap 2 — real fixes bundled under a `chore(...)` commit type

PR #554 carried three genuine runtime crash fixes but was squashed as
`chore(lint): adopt the Vue-3 ESLint preset`. `chore` does not trigger a release:

```
Analyzing commit: chore(lint): adopt the Vue-3 ESLint preset ...
The commit should not trigger a release
Analysis of 2 commits complete: no release
There are no relevant changes, so no new version is released.
```

Result: fixes merged, CI green, Release run **success**, zero consumers reached.
Recovery = land an empty `fix:` release-marker commit describing what is being
shipped (nextcloud-vue PR #555 → `2.1.0-vue3.3`).

**Rule:** a commit type is a release *instruction*, not a label. Fixes bundled under
`chore`/`refactor`/`docs` are invisible to release automation and stay unshipped.
Squash titles matter more than the PR body — semantic-release only reads commits.

## Related monitoring trap (self-inflicted, same class)

A poll loop that breaks on "latest Release run is completed" matches the *previous*
run instantly and reports success before any new run is queued. Gate on the thing
you actually care about — the published version changing — not on a run status.

Prerelease semver note: `^2.1.0-vue3.1` DOES match `2.1.0-vue3.2/.3` (same
major.minor.patch tuple), but would NOT match `2.2.0-vue3.1`. If semantic-release
bumps the minor, dependent apps need an explicit re-pin, not `npm update`.

See also [[ncvue-semrel-publish-and-manual-fallback]], [[ncvue-dist-sideeffects-treeshake-empty-render]].
