---
name: launchpad-release-tarball-lacks-data
description: "The launchpad release tarball leaves out data/ (demo seed, showcases, mijn-werkdag template), so launchpad:demo:load and templates fail on any release or App Store install"
metadata:
  type: reference
  node_type: memory
  hub: hub_build-deps-e2e
  visibility: public
---

Found 27 Nov 2026 on `launchpad-1.1.23-unstable.20261127110215.tar.gz`. The tag holds `data/demo-seed/zuiddrecht-boards*.json`, `data/demo-showcases/*/*.zip` and `data/templates/mijn-werkdag.json`, and the release package contains none of them. `DemoSeedService` reads `dirname(__DIR__, 2) . '/data/demo-seed/'`, so `occ launchpad:demo:load`, the showcases and `launchpad:template:install mijn-werkdag` break on every install that does not come from a git clone. The :8080 dev env never shows it because it mounts the clone.

Workaround in [[zuiddrecht-demo-repo]]'s Dockerfile: extract `*/data/*` from `github.com/ConductionNL/launchpad/archive/refs/tags/<tag>.tar.gz` into the app folder. Cause: the SHARED `ConductionNL/.github` release.yml rsync has `--exclude='/data'` for every app (only launchpad reads app-root data/ at runtime; others keep dev fixtures there). Fix 27 Nov 2026: `.github#964` adds an `extra-rsync-includes` input placed before the default excludes (empty default, no other package changes); `launchpad#2227` passes the three data/ folders from each release job. Merge #964 FIRST: a caller passing an unknown input fails its release run. Once a launchpad release ships data/, drop the source-archive workaround from the zuiddrecht Dockerfile.

Related: [[connext-demo-environments]] (release-tarball installs).

**Resolved 27 Nov 2026.** Both PRs merged (.github#964 on main, launchpad#2227 into development). Releases from `v1.1.24-unstable.20261127140104` on ship all 11 data/ files. zuiddrecht#4 bumped to 1.1.25 and dropped the source-archive workaround. Releases older than that still lack data/. Any other app that needs runtime files under an excluded path can use `extra-rsync-includes` the same way.
