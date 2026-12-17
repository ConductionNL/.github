---
name: a-branch-switch-desynchronises-the-app-from-its-tests
description: "js/ is gitignored and the container bind-mounts the checkout, so switching branches leaves the running app built from the OLD branch while the tests are the new one."
metadata:
  node_type: memory
  type: reference
  originSessionId: 28343746-5eb0-4045-a5f0-d08575b13661
  modified: 2026-09-08T11:02:30.531Z
  hub: hub_ci-stale-world
  visibility: public
---

Local e2e "verification" can be measuring the wrong build entirely.

    docker inspect nextcloud --format '{{range .Mounts}}{{.Source}} -> {{.Destination}}{{"\n"}}{{end}}'
    …/apps-extra/planix -> /var/www/html/custom_apps/planninq

The container **bind-mounts the host checkout**, so the running app IS whatever
is on disk. And `/js/` is **gitignored** — the bundle is a build artifact that
`git checkout` never touches.

🔑 **So switching branches changes the TESTS and leaves the APP alone.** I
switched from `fix/deep-links…` to a branch off `origin/development`, ran the
suite, and got 6 failures in `app-chrome.spec.ts` — a file I had not touched.
After `npm run build`, **all 7 passed**. The failures were entirely an artifact
of a bundle built at 23:22 from another branch.

⚠️ **It cuts the other way too, and that is worse.** My label and reminder tests
"passed" against that same stale bundle before I noticed. A green from a stale
bundle is not evidence about the branch you are on.

**Always `npm run build` after a branch switch, before believing any local e2e
run.** Cheap check: `ls -l --time-style=+%H:%M js/<app>-main.js` against the
time you switched.

CI does not have this problem — the shared workflow runs its own "Build app
frontend" step — which is exactly why it is a LOCAL-only trap and why a local
red can be pure noise.

Related: [[the-node-i-tested-is-not-the-node-that-runs]],
[[a-committed-generated-blob-goes-stale-on-the-branch]].
