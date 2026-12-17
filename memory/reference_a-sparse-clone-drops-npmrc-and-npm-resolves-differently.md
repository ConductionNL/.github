---
name: a-sparse-clone-drops-npmrc-and-npm-resolves-differently
description: A sparse clone of only package.json + lockfile left out .npmrc (legacy-peer-deps=true in 8 fleet repos), so npm ERESOLVEd on peer ranges the repos tolerate; 8 of 18 "lock out of sync" failures were the instrument
metadata:
  type: reference
  node_type: memory
  hub: hub_ci-local-verdicts
  visibility: public
---

2026-09-27, relaxing the dexie pin fleet-wide. To avoid full clones I sparse-checked-out `package.json`, `package-lock.json`, `.github/dependabot.yml` and verified each edit with `npm ci --dry-run`. Eight repos "failed" with `ERESOLVE could not resolve` (integriq: `@babel/core@8.0.1` vs `@babel/preset-env@7.29.7`), and I first read it as "development is broken for everyone".

It wasn't. Two instrument faults stacked:
1. **`.npmrc` was not in the sparse set.** integriq, stackiq, larpinq, dossiq, pipelinq, shillinq, decidiq and hermiq carry `legacy-peer-deps=true`; without the file npm applies strict peer rules the repo never uses. The eight that "failed" were EXACTLY the eight with that line; every repo without it passed.
2. **`npm ci --dry-run` re-resolves the tree like `npm install`**, so it reports peer conflicts a real `npm ci` (install-from-lock, refuses only on a package.json/lock mismatch = EUSAGE) never hits.

🔑 **A sparse or partial checkout must include `.npmrc` (and `.nvmrc`, `.yarnrc`) whenever npm runs in it.** Config files change the answer without appearing in the diff.
🔑 **A failure that splits the fleet cleanly by some repo property is a signal about the instrument**: diff the passing and failing repos' config before blaming the change.
🔑 A real `npm ci --ignore-scripts` + `rm -rf node_modules` is the honest lock check; `--dry-run` is not.

Related: [[the-instrument-answers-about-something-adjacent]], [[i-asked-for-a-subset-and-then-reasoned-about-the-whole]].
