---
name: npm-locks-a-github-shorthand-as-git-ssh-and-ci-still-installs-it
description: "npm rewrites a github: (or https) git dependency to git+ssh:// in package-lock.json, but npm ci falls back to https for a public repo, so CI without an SSH key still installs it"
metadata:
  type: reference
  node_type: memory
  hub: hub_build-deps-e2e
  harvested_from: 741fa9c3-48b2-467d-ab04-59de3374f440.md
  visibility: public
---

2026-09-19, conduction-website consuming `docusaurus-plugin-portaliq` from a pinned git SHA (the plugin was not on npm). `"github:ConductionNL/docusaurus-plugin-portaliq#1bed5e0"` landed in `package-lock.json` as `git+ssh://git@github.com/...`. Switching package.json to the explicit `git+https://` form did not help: npm canonicalises the lockfile entry to `git+ssh` regardless.

It looked like a guaranteed CI failure (no deploy key on the runner). Tested instead of assumed: `GIT_SSH_COMMAND=/bin/false npm ci` exited 0 and installed the package, because npm falls back to https for a public repo. A PRIVATE repo would not fall back.

Side trap from the same hour: running `npm ci` in a directory while a build is reading its `node_modules` wipes them under the build ("Cannot find package 'merge2'"). That is a self-inflicted collision, not a code fault.

**How to apply:** a git dependency on a public ConductionNL repo is safe in CI; on a private one, verify with SSH disabled before merging. Prefer publishing to npm (the fleet uses OIDC trusted publishing, which needs a one-time npmjs.com registration per package).

Related: [[conduction-website-publish-flow]]
