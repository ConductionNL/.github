---
name: a-landing-checkout-without-node-modules-fails-check-manifest
description: "When a landing or lane checkout loses or has stale node_modules/vendor (disk cleanup, pause), check:manifest and check:specs fail with 'No v2 schema candidate resolved', which looks like a broken PR"
metadata:
  type: reference
  node_type: memory
  hub: hub_ci-stale-world
  harvested_from: c16bbb9a-fbd5-4a4c-8e6d-f8e40d55819f.md
  harvest_run: 2026-10-19-0900
  visibility: public
---

learniq, 2026-09-28 and again 2026-10-01: a disk cleanup removed `vendor/` and `node_modules/` from several `~/memcap-work/lq-lanes/*` clones; once the landing checkout was stale at nextcloud-vue 2.57.1. `check:manifest` and `check:specs` then fail with "No v2 schema candidate resolved". The landing script also stops silently when the checkout has unpushed commits (e.g. a local merge commit).

**How to apply:** before landing or on resume, fast-forward `development`, then reinstall from the lockfile (`npm ci`; `composer install --ignore-platform-reqs` because this box lacks bcmath and soap), and push or reset any local merge first.

Related: [[landing-squash-prs-in-series-needs-the-test-suite-between-merges]]
