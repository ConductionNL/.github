---
name: gh-api-contents-reads-the-default-branch-which-is-months-stale
description: I measured what every app pins by reading package.json over the API without a ref, got main instead of development, and told Ruben a correct release had reached nobody.
metadata:
  type: reference
  node_type: memory
  hub: hub_ci-stale-world
  visibility: public
---

# `gh api .../contents/<file>` reads the DEFAULT branch, and in this fleet that is `main`

2026-09-19. To check whether a freshly published `@conduction/nextcloud-vue@3.4.0` would
reach its consumers, I read `package.json` from thirteen repos with:

```
gh api repos/ConductionNL/<repo>/contents/package.json
```

Every one came back `"@conduction/nextcloud-vue": "^2.37.0"`, so I concluded the whole
fleet was on the 2.x line, that the release reached nobody, and I told Ruben so.

**The API defaults to the repository's default branch. In this fleet that is `main`, and
`main` is months behind `development`.** Measured on `?ref=development` the same minute:

| repo | on `main` | on `development` |
|---|---|---|
| dossiq | ^2.37.0 | **^3.2.0** |
| openregister | ^2.37.0 | **^3.2.0** |
| filinq | ^2.37.0 | ^2.39.0 |
| integriq | ^2.37.0 | ^2.37.0 |

Fourteen of twenty consumers are on `^3.2.0` on `development`. The migration to 3.x had
already happened; I had been reading a snapshot from before it.

🔑 **Always pass `?ref=development` to a contents read in this fleet**, or use
`gh api repos/<r>/contents/<path>?ref=<branch>`. The same applies to `gh search code`,
which indexes the default branch.

🔑 **The real gap was one level down anyway**: dossiq's `package.json` admitted 3.4.0 and
its `package-lock.json` pinned 3.2.0, so `npm ci` installs 3.2.0 regardless of the range.
A range is a permission; the lockfile is the decision.

This is the same base mistake as [[the-diff-base-already-contains-the-work]] and the
`procest/_ledger` one an hour earlier, where I searched the tree of `main` in a repo whose
CLAUDE.md says to work on `development`. Three times in one day, twice after I had
corrected other agents for it.

## And it answers NOTHING for a file over 1 MB (2026-09-25)
`gh api repos/O/R/contents/package-lock.json?ref=development --jq .sha` printed nothing for all 21 fleet repos (lockfiles are >1 MB), and my loop reported every app as "no-lock". A failure that reads as a finding. 🔑 Take the blob SHA from `git/trees/<ref>` and read `git/blobs/<sha>` with `Accept: application/vnd.github.raw`; that works to 100 MB.
