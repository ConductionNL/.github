---
name: isolated-clone-build-wave-vendor-symlink-hazard
description: "Recipe for running sequential sonnet build agents in isolated clones — vendor symlink trap, container test commands, and why builds must serialize on routes.php"
metadata:
  node_type: memory
  type: reference
  originSessionId: 62006e25-8bbc-4e3a-89d5-a641e6a874e7
  modified: 2026-07-28T09:37:37.621Z
  hub: evergreen-refs
  visibility: public
---

Running a wave of build agents against a bind-mounted app checkout (openbuild, openregister) requires **isolated clones under `/home/rubenlinde/gate19-worktrees/<name>`**, never the shared `apps-extra/<app>` checkout — that one is bind-mounted into the live Nextcloud and shared with concurrent sessions.

🔥 **Vendor symlink trap.** In some app checkouts `vendor/` is a **git-tracked symlink**. Running `composer install` inside a container replaces it with a **root-owned real directory**, which surfaces as `D vendor` in `git status`. A `git add -A` / `git add .` then commits the symlink deletion. Every build agent must be told: stage **explicit paths only**, then verify with `git show --stat HEAD | grep vendor` returning nothing. (In openbuild `vendor/` is actually gitignored, so the symptom differs per repo — check `git check-ignore -v vendor` first.) Cleanup needs a container `rm -rf` because the files are root-owned: also `.phpunit.cache`, `phpqa`, `node_modules`.

🔥🔥 **Never `cp -r` a vendor dir into a test clone — run `composer install`.** (2026-07-28) Copying `apps-extra/openregister/vendor` into an isolated clone silently produced an **empty `vendor/symfony`** (the source is `www-data`-owned; no symlinks involved — the copy was just partial, and I had suppressed its stderr with `2>/dev/null`). The app enabled, all routes answered, the node catalog returned 12 nodes — and only *executing* a flow failed, with a bare `Interface "Symfony\Component\Workflow\MarkingStore\MarkingStoreInterface" not found` surfacing as `status: failed` on 2 of 11 e2e tests. 🔑 That reads exactly like a code regression on merged `development`; it wasn't. **Assert on the deployed artifact, not the copy's exit status**: `ls -d <deployed>/vendor/<key-dep>` before trusting any e2e verdict, and never suppress stderr on a bulk copy. Same family as [[hermiq-bindmount-docker-cp-writes-checkout]].

**Container test recipe** (host PHP 8.2 is too old — see [[hermiq-phpunit-via-nextcloud-container]]):
```
docker run --rm -v $PWD:/app -w /app $(docker inspect nextcloud --format '{{.Config.Image}}') \
  php vendor/bin/phpunit -c phpunit-unit.xml
```
Frontend: `npx vitest run`, `npx eslint`, `npx stylelint`. Gates: `run-hydra-gates.sh --scope-to-diff origin/development`.

🔑 **Serialize builds that share files.** Every OpenBuild change added routes to `appinfo/routes.php`, and sibling changes touched the same `AutomationCompilerService.php` / `AutomationEditDialog.vue`. Running them in parallel collides on merge. Correct pattern: each agent clones fresh from `development` **after** the previous one admin-merges, so it inherits prior work and never conflicts.

🔑 **Demand pre-existing-failure proof.** Agents that claim "gate failure is pre-existing" must reproduce it on a pristine clone of `origin/development` or via `git show origin/development:<file>` byte-comparison. Agents did this correctly for gate-30 (effective-manifest-crossref) and gate-46 (spec-anchor-existence), which are genuinely pre-existing on openbuild development.

⚠️ Spend limits and process restarts kill background agents mid-run. Their transcripts survive: resume with SendMessage rather than restarting, and inspect the clone's `git status` / task checkboxes first to see how far they got. Related: [[parallel-agent-worktrees]], [[no-deploy-to-shared-dev-instance]].

- 2026-11-19: same family for node_modules: launchpad .gitignore had `/node_modules/` (directory only), so worktrees committed a node_modules SYMLINK (8ddee473b, 8dfba19b5); merging development replaced real node_modules with it and JS checks broke silently. Fix: ignore `/node_modules` (no trailing slash).
