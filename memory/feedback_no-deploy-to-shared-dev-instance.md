---
name: no-deploy-to-shared-dev-instance
description: SUPERSEDED 2026-08-15 — deploying to the shared :8080 dev instance is now the PREFERRED way of working. The mechanical hazards below are still real and still apply.
metadata:
  node_type: memory
  type: feedback
  originSessionId: 3b741a08-1cd4-4bd4-95d4-c49a3a48f35e
  modified: 2026-08-15T19:38:17.882Z
  hub: hub_git-safety
  visibility: public
---

## ⚠️ The prohibition is SCRAPPED (2026-08-15)

The user's instruction: *"Lets scrap that rule 'never deploy to the shared dev
instance', we prefer to work on the shared dev instance nowadays."*

**Deploying to `:8080` is now normal and expected.** Do not refuse it, do not
route around it with a disposable rig by default, and do not warn about it as a
policy violation.

**Why:** the fleet's work is increasingly cross-app, and a disposable rig with
one app installed cannot show whether a change actually works alongside the
other ~40 apps. The shared instance is the realistic environment.

## What is still TRUE, because it is mechanics, not policy

The hazards below are why the old rule existed. They did not go away — they are
just no longer a reason to refuse. They are a reason to be careful.

1. **The served apps BIND-MOUNT from the host git checkouts.** `docker inspect
   nextcloud` resolves `custom_apps/<app>` to `apps-extra/<app>`, including
   docker-desktop hash paths. So `docker cp` into the container **writes
   through into the host working tree**, and `sed -i` inside the container
   edits the repo. That is how a mutation once got committed and pushed
   ([[mutation-test-through-a-bind-mount-shipped]]).

2. **Other workstreams share those checkouts** and move their branches
   underneath you ([[shared-checkout-branch-switched-under-me]]).
   Before switching a shared checkout's branch, check `git status` for
   uncommitted work that is not yours, and never `git clean` / `checkout .`
   to tidy up ([[no-git-clean]]).

3. **`occ upgrade` migrates the SHARED database.** It affects every app on the
   instance, not just yours.

4. **`js/` is gitignored**, so a branch switch alone gives a checkout with no
   bundles and the app renders a blank page. Build after switching.

5. **A rebuild does not move Nextcloud's `?v=`** — clear the browser cache
   before believing any post-deploy measurement
   ([[api-green-is-not-ui-green]]).

## The working shape

Switch the checkout, `npm ci` + build, `occ upgrade`, verify in a browser with
a cleared cache. Announce what you are doing to a shared resource, and leave it
in a working state.
