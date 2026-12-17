---
name: preset-publish-died-with-codeberg
description: "@conduction/docusaurus-preset has no working release path — its semantic-release job lived on the retired Codeberg, and manual npm publish needs an OTP only the human can give"
metadata:
  node_type: memory
  type: reference
  originSessionId: 3013ccf0-4be7-4736-be12-48a4ca04d622
  modified: 2026-08-05T17:59:33.827Z
  hub: hub_release-and-branch-protection
  visibility: public
---

`@conduction/docusaurus-preset` **cannot currently be published by CI or by
me.** Confirmed 2026-08-05 while trying to ship a component change to
www.conduction.nl.

Two independent blockers:

1. **The release automation is Codeberg residue.** The only publish job is
   `.forgejo/workflows/release-npm.yml` (semantic-release-monorepo,
   `working-directory: docusaurus-preset`, tags `docusaurus-preset-v*`). It
   ran on Codeberg, which was retired 2026-08-04. **Nothing on GitHub
   replaced it.** `.github/workflows/` holds only `pages.yml` and
   `app-downloads.yml`.
2. **Manual `npm publish` fails `EOTP`** — the `info-conduction` account
   requires a one-time password, which needs a browser and the second
   factor. `npm whoami` succeeding says nothing about being able to publish.

🔑🔥 **The tell was visible before I tried: `docusaurus-preset/package.json`
says `0.1.1` while npm serves `3.28.0`, and the repo has NEVER contained a
3.x version.** The real versions only ever existed as semantic-release git
tags. A package.json version wildly behind the registry means the version
is computed at publish time by automation — so find that automation and
check it still runs before planning any release.

**Publishing by hand, when someone with the OTP does it:** next version by
semver from the npm `latest` (feat ⇒ minor), then

```bash
cd docusaurus-preset
npm version <next> --no-git-tag-version
npm publish --access public          # prepack bundles tokens.css
git checkout package.json src/css/tokens.css   # prepack REWRITES tokens.css in the tree
```

⚠️ `prepack-bundle-css.js` overwrites the working-tree `src/css/tokens.css`
(12-line relative-import stub) with the 436-line bundled build. Restore it
or that generated file gets committed. Also tag `docusaurus-preset-v<next>`
to keep the semantic-release tag lineage intact.

**The workaround that shipped:** vendor the component into the consuming
site (`src/components/CookieCli/`) with a README stating where the original
lives and how to delete the copy, and a comment on the import. Verified the
copy was what shipped by restoring the package's own files to the published
version and re-grepping the bundle — see
[[docusaurus-stale-cache-manufactures-a-phantom-bug]].

Same shape as the fleet-wide lesson in
[[second-live-ci-on-codeberg-invisible-to-github]]: work that
looks automated is running nowhere.
