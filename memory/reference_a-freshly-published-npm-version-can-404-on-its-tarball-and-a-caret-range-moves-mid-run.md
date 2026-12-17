---
name: a-freshly-published-npm-version-can-404-on-its-tarball-and-a-caret-range-moves-mid-run
description: "Right after nextcloud-vue publishes, registry metadata is live while the tarball still answers 404, and a ^x.y range in a lane's lockfile silently resolves to a newer release published mid-run."
metadata:
  type: reference
  node_type: memory
  hub: hub_build-deps-e2e
  harvested_from: e7f5038b-4a0d-433d-b9dd-e4a887517d1d.md
  harvest_run: 2026-11-23-0900
  visibility: public
---

- 2.86.0: `npm install` failed because the tarball answered 404 from registry.npmjs.org although the metadata listed the version. Wait and retry; do not vendor a tarball path.
- A bump lane opened PRs for ^2.88.0 and 2.89.0 was published mid-run; decidiq and portaliq lockfiles resolved 2.89.0, only pipelinq was 2.88.0. The lane had to rewrite package.json ranges, titles and PR bodies to ^2.89.0.
- A bump lane also found portaliq development's lockfile out of sync with package.json (`npm ci` failed on a missing pinia); the bump PR's lockfile fixed it.
**How to apply:** state the exact resolved version in the PR body after `npm ci`, not the range you intended; if npm 404s on a version the metadata lists, retry later instead of working around it.

Related: [[unpublished-npm-pin-green-from-cache]] [[ncvue-app-lib-resolution-and-beta-publish]]
