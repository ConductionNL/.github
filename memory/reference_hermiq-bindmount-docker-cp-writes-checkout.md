---
name: hermiq-bindmount-docker-cp-writes-checkout
description: "hermiq IS bind-mounted into the nextcloud container, so docker cp to /var/www/html/custom_apps/hermiq writes straight into the MAIN CHECKOUT working tree"
metadata:
  node_type: memory
  type: reference
  originSessionId: 78f43279-c7e3-4c1f-986c-92330e3f6ec2
  hub: dev-environment
  visibility: public
---

🔥 **`/var/www/html/custom_apps/hermiq` is a BIND-MOUNT of `apps-extra/hermiq` (the main checkout).**
`docker cp <file> nextcloud:/var/www/html/custom_apps/hermiq/...` does NOT write into a container layer —
it writes **into the user's working tree**, on whatever branch that checkout currently has (often another
session's `wip/*` branch). It will silently clobber uncommitted work on the paths you touch.

## How I got this wrong (2026-07-16)
I ran `docker inspect nextcloud --format '{{range .Mounts}}...' | grep -iE 'custom_apps|hermiq' | head`
— **`| head` truncated at 10 mounts and hermiq sits below that**. I concluded "hermiq is NOT bind-mounted;
deployed via docker cp" and then cp'd ProviderFactory.php, BrokerHttpClient.php, manifest.json, test files
AND a temporary `DIAG429` diagnostic build into it. Got lucky: the checkout was on a branch that already
contained the same commits once my PRs merged, so `git diff origin/development` came back empty and the
diagnostic had been restored. A subagent caught the real mount topology and refused to docker cp for
exactly this reason — it ran tests in a throwaway container against a scratch copy instead.

**NEVER `| head` a mount list.** Check with `docker inspect nextcloud --format '{{range .Mounts}}{{.Source}} => {{.Destination}}{{println}}{{end}}' | grep -i <app>` and no truncation.

## Consequences / rules
- Before ANY `docker cp` into `custom_apps/*`: verify the mount, then `git -C <checkout> status` to see whose
  branch and whether the target path has uncommitted changes. Many apps here are bind-mounted
  ([[dev-container-topology]], [[bind-mount-app-for-testing]]).
- To test a change WITHOUT touching the checkout: copy the app to a scratch dir and run a throwaway
  container against that, or run PHPUnit in the worktree.
- A "temporary diagnostic build" deployed this way is a **working-tree edit on someone else's branch** —
  if the session dies before restore, it looks like their uncommitted work. Restore in a `finally`-shaped
  step, and prefer not doing it at all.
- Related: [[no-deploy-to-shared-dev-instance]], [[no-destructive-git]],
  [[parallel-bash-calls-cwd-race]].
