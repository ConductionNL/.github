---
name: ops-incidents
description: "Hosted infrastructure and ops: deploys, DNS, Cloudflare, servers, external services and their incidents"
metadata:
  type: reference
  node_type: hub
  visibility: public
---
# Ops incidents (topic file)

**Belongs here:** anything outside the local box that runs or serves something.
**Not here:** the local box → [[dev-environment]]

> Split out of MEMORY.md 2026-07-13 to keep the index under its size budget.

- 🔥🔥 [One poison bg job bricks WHOLE fleet cron](reference_one-poison-bgjob-bricks-whole-fleet-cron.md) — FATAL-at-construct escapes cron try/catch. Fixed doriath#119+or#2122. 🔑 `loglevel 2`.
- 🔥🔥 [nextcloud.log 163GB → Docker disk 0 → Postgres PANIC](reference_nextcloud-log-163gb-filled-docker-disk-postgres-panic.md) — the full device is Docker's, not the host's (`docker exec <c> df -h /`). Fix=`cp /dev/null`.
- 🔥🔥 [docker-cp app-bump → needsDbUpgrade bricks 8080; concurrent occ upgrades COLLIDE](reference_docker-cp-appbump-triggers-occ-upgrade-and-shillinq-repair-storm.md) — recovery = ONE occ upgrade run to completion. 🔑 another session's bump = WAIT, don't force.
- [WIP-preserve conflict markers](reference_wip-preserve-conflict-markers.md) — grep `<<<<<<<` before merge/push.
- [Don't disable openregister](reference_openregister-disable-cascade-500.md); [NC Mail blank page](reference_nc-mail-blank-openregister-global-injection.md); [WSL restart → postgres crash](reference_wsl-docker-bindmount-postgres-crash.md) — `docker start`.
- 🔥🔥 **custom_apps MOUNT DESYNC + postgres recreation → cascade of misleading 500s/404s (2026-07-23).** After a docker stop/start (or Docker Desktop/WSL churn) the per-app bind mounts come up EMPTY: `custom_apps/<app>` dir exists but has no `appinfo/info.xml` → app 404s, not in `occ app:list`, "gutted". SEPARATELY, conduction-postgres getting RECREATED gives it a new IP → Docker embedded-DNS (127.0.0.11) lag → nextcloud can't resolve `conduction-postgres` → DB 500s that LOOK like app bugs (I misread a transient `Unknown named parameter $organisationMapper`/SystemEntityObjectAdapter 500 as a concurrent session's code breakage — it was really opcache+DNS, cleared on restart with code UNCHANGED). **FIX = `.github/dev-up.sh`** (idempotent: waits for mounts VISIBLE via info.xml count not `ls`, restarts container once if partial, chowns custom_apps, clears maintenance, `occ upgrade` only if needsDbUpgrade, re-enables Conduction apps). Don't kill an in-flight `occ upgrade` (bricks instance) and don't yank docker networks — dev-up.sh handles it. **Lesson: 500/404 during dev churn = infra (mount/DNS/opcache/upgrade), verify with `docker inspect nextcloud` mounts + `getent hosts conduction-postgres` BEFORE blaming code.**
- OR opcache 500s — [dup-import](reference_openregister-duplicate-import-opcache-500.md); [#[Override] fatal](reference_opcache-graceful-override-fatal.md).
- [OR re-import version-gate + force corruption](reference_or-register-import-version-gate-and-force-corruption.md) — APP-version gated; force=true drops schema linkage.
- [OR magic-table UNION out-of-memory](reference_or-magic-table-union-max-locks.md) — max_locks_per_transaction=1024.
- [Unversioned JS → stale bundles](reference_dev-instance-unversioned-js-stale-bundle.md) — browser_close+re-nav or Ctrl+Shift+R.
- [App version-mismatch → instance-wide 503](reference_app-version-mismatch-instance-503.md) — fix=occ upgrade.
- [Manifest validation discards backend delta](reference_manifest-validation-discards-backend-delta.md) — one invalid page kills merge. [[ncvue-manifest-feature-version-gating]]
- NC34 — [fleet compat](reference_nc34-fleet-compat-sweep-2026-06-16.md); [double bg-jobs crash](reference_nc34-double-background-jobs-crash.md).
- [AppHost blank-settings on NC34](reference_apphost-blank-settings-nc34-load-order.md) — TRAP: never include OR's vendor/autoload.php.

## ⚠️🔥 packagist's advisory API goes down and reads as "CVEs found" (2026-08-09, ✅ .github#320)

**Three times in one day** (openbuild ×2, procest, larpingapp) `Security (composer)`
went red on a **packagist network timeout / HTTP 502** — not a CVE.
`composer audit --locked` reported none each time.

🔑 **The npm arm of the SAME step already treats an unreachable advisory feed as
an outage** — its comment says *"not a security finding, and must not hard-fail
CI"*. **The composer arm has no equivalent.** A 2026-08-06 incident in that same
file records this going red across **all 16 repos at once**.

⚠️ **The fix must NOT be `|| true`.** An audit that could not reach the feed has
produced **no verdict**, and that file's own comment explains why silence is
worse: *"A SKIPPED JOB RENDERS AS A GREY TICK, NOT A RED X."* By that argument
the **npm arm's current tolerance is itself too quiet.** Distinguish
*feed-unreachable* from *no-advisories* explicitly, and say which happened.
- 🔴**"LANE COMPLETE" IS NOT THE END OF THE AGENT**: I deleted a merged lane's clone right after its report; it re-fired into a missing directory → [deleted-live-clone](reference_i-deleted-a-lanes-clone-after-its-final-message-while-it-was-still-working.md). 🔑delete clones at the end of the wave, not after the report.

## Moved from MEMORY.md 2026-10-05 (index over budget, links preserved)

- 🔴**A DISK CLEANUP REMOVED `vendor/` FROM A FOLDER A RUNNING CONTAINER MOUNTS** (lq-throwaway, 02 Oct) → [mounted-vendor](reference_removing-vendor-from-a-folder-that-backs-a-running-instance.md). 🔑list docker bind mounts first; `/proc/*/cwd` cannot see them.
- 🔴**A SECOND LANE ON A REPO MUST READ THE FIRST LANE'S STATE.md FIRST**: lane B rebuilt 4 pushed fixes → [sibling-state](reference_a-second-lane-on-the-same-repo-must-read-the-first-lanes-state-before-building.md). 🔑also: classifier 'no verdict' = outage, retry once, no new lanes.


## Moved from MEMORY.md (2026-10-09 compaction)
- 🔴**cloud.conduction.nl: admin is `cluade`; update apps via appstore OCS POST + password; a big jump (dossiq 0.4.0→0.4.48) left it in maintenance until `occ upgrade`** → [cloud-updates](reference_updating-apps-on-cloud-conduction-nl.md).

## Moved from MEMORY.md (14 Oct 2026)
- 🔴**STARTING ~13 LANES AT ONCE ON A COLD MACHINE CRASHED WSL 3× IN 13 MIN** (9 Oct) → [lanes-crash-wsl](reference_starting-a-dozen-lanes-at-once-crashed-wsl.md). 🔑recover in waves, `--maxWorkers=2`, re-check mounts.

<!-- MEMBERS:BEGIN generated by tools/memory_graph.py members, do not edit -->

## Members (44)

- [[codeberg-container-builds]]: Codeberg shared runners CANNOT build container images (no docker/socket/buildah/podman) — woo/tilburg container CI needs a self-hosted Forgejo runner
- [[a-queued-pages-deploy-republishes-an-older-tree]]: A green GitHub Pages deploy can serve a stale page for one path: Fastly holds the old object and query-string cache-busting does not work on Pages. Diagnose with the `age` header and a control file, not by re-deploying.
- [[a-second-lane-on-the-same-repo-must-read-the-first-lanes-state-before-building]]: openregister lane B rebuilt four fixes lane A had already pushed, because its brief pointed at one draft file and not at lane A's STATE.md; also the mid-outage rule for the auto-mode classifier
- [[app-version-mismatch-instance-503]]: Any custom_app whose deployed info.xml version > its DB installed_version puts the WHOLE Nextcloud instance into upgrade-required 503 mode
- [[apphost-blank-settings-nc34-load-order]]: AppHost-adopting apps blank ALL NC Settings on NC34 via 3 stacked causes (registration-order, registerRepairStep removal, needsDbUpgrade drift) — fixes + the OCP-shadow trap
- [[cloudflare-email-sending-gives-a-tenant-plain-smtp]]: Cloudflare Email Sending offers plain SMTP (smtp.mx.cloudflare.net:465, implicit TLS, user api_token, an Email Sending: Edit token as password) that Nextcloud can use directly; needs Workers Paid; chosen route for noreply@zuiddrecht.nl in Oct 2026
- [[codeberg-ip-abuse-governor]]: Codeberg abuse bans are per-IP not per-token; route all API calls through the per-IP rate governor + circuit breaker
- [[conduction-cloudflare-pages-failover]]: How the whole *.conduction.nl fleet was failed over to Cloudflare Pages/Workers during a GitHub Pages outage; reusable playbook + gotchas.
- [[conduction-docs-cloudflare-workers-hosting]]: procest.conduction.nl docs are hosted as a Cloudflare Worker (static assets), not GitHub Pages/Pages; how to publish + which token works
- [[conduction-website-deploy-and-preset]]: How conduction.nl actually deploys (Cloudflare Pages, manual wrangler) + the docusaurus-preset publish flow and its unpublished-component gotcha
- [[conduction-website-deploy-topology]]: How www.conduction.nl actually deploys — CF Pages (not the CI Worker), direct-upload via local wrangler, plus the BlogSeriesNav build break and branch-divergence trap
- [[conduction-website-publish-flow]]: How conduction.nl actually publishes — development is the source of truth, GitHub main is ~300 commits stale, deploys are wrangler direct-upload with --branch as a pure label, and i18n/nl carries its own frontmatter slugs
- [[docker-cp-appbump-triggers-occ-upgrade-and-shillinq-repair-storm]]: A docker-cp deploy with a bumped info.xml <version> puts 8080 into needsDbUpgrade (whole instance 503s at login); recovery = ONE occ upgrade, but parallel Claude sessions collide + shillinq re-imports its whole register on every update
- [[github-pages-cname-drop-recovery]]: GitHub Pages incidents can silently drop a repo's custom-domain binding (site 404s everywhere); how to diagnose, rebind, and the GHCR fallback image.
- [[i-deleted-a-lanes-clone-after-its-final-message-while-it-was-still-working]]: A subagent's "Lane complete, merged" message is not the end of its process; I removed its clone and it was still running a confirming check inside it (2026-09-14)
- [[identity-conduction-cloudflare-worker-deploy]]: How identity.conduction.nl (design-system brand kit) is built and deployed — Cloudflare Worker, not GitHub Pages; since 8 Dec 2026 deployed by GitHub Actions identity-worker.yml on every push to main
- [[manifest-validation-discards-backend-delta]]: One invalid manifest page silently kills the whole /api/manifest backend delta (nav/case-type menus don't appear)
- [[mijn-portals-worker-serves-portals-on-their-own-host]]: mijn.conduction.nl and mijn.commonground.nu are served since 18 Dec 2026 by Cloudflare Worker mijn-portals proxying to cloud.conduction.nl (AIO answers one domain); same-zone Worker fetches break on Flexible SSL unless a page rule sets cloud.conduction.nl/* to SSL strict
- [[nc-mail-blank-openregister-global-injection]]: NC Mail app renders a blank page on the dev instance — not a Mail version bug; openregister injects a forked Vue lib onto every page
- [[nc34-double-background-jobs-crash]]: NC34 occ upgrade crashes if an app's info.xml has two <background-jobs> blocks; also recreate can drop individual app mounts
- [[nc34-fleet-compat-sweep-2026-06-16]]: NC34 fleet compatibility sweep — removed OC\\Server getters, PHP 8.4, per-app results
- [[ncvue-manifest-feature-version-gating]]: nc-vue manifest features are version-gated (menuItem.query, children keyed-merge); USE_LOCAL_LIB sibling shadows node_modules
- [[nextcloud-base-prs-need-robert-and-a-manual-argo-sync]]: A Nextcloud-base platform PR is reviewed by Robert Zondervan (rjzondervan), merges only in the platform window (Mon to Thu after 17:00), and goes live only after a human syncs the Argo app nextcloud-platform-bootstrap
- [[nextcloud-base-tenant-install-and-config-traps]]: How ConductionNL/Nextcloud-base installs apps and configures a tenant, and the traps found in Oct 2026: the nginx text in common.yaml is never deployed, per-host HSTS annotations do nothing, create-tenant-secret.sh regenerates every password, mail is off fleet-wide
- [[nextcloud-base-tenant-provisioning-facts]]: How a tenant is created on the Argo platform (measured 14 Dec 2026): tenant file, ApplicationSet, ESO admin password, platform.commonground.nu portal as PR writer, NO required review on tenant PRs, repo is PUBLIC
- [[nextcloud-log-163gb-filled-docker-disk-postgres-panic]]: 2026-07-24 outage: nextcloud.log grew to 163GB, filled the Docker disk to 0 bytes, and Postgres PANICked in an unrecoverable checkpoint loop — fix is truncating the log, not pruning volumes
- [[nextcloud-vue-docs-hosting-and-styleguide]]: nextcloud-vue.conduction.nl docs hosting, the /styleguide playground iframe, and the CF DNS-token gotcha
- [[nginx-add-header-replaces-inherited]]: An add_header in a nested nginx location DISCARDS every inherited add_header — security headers vanish from exactly the JS/CSS responses; plus an uncached index.html ships stale SPA bundles forever
- [[one-poison-bgjob-bricks-whole-fleet-cron]]: One app's background job type-hinting a non-existent OCP class (doriath PurgeAuditLogJob → OCP\\AppConfig\\IAppConfig) aborts the ENTIRE cron run, silently killing background jobs fleet-wide
- [[opcache-graceful-override-fatal]]: Instance-wide 500 with \"#[\\Override] no matching parent method\" after many deploy+graceful cycles = stale opcache; fix is docker restart
- [[opencatalogi-directory-outage-2026-07-02]]: directory.opencatalogi.nl federation host is broken (old OR → 500 AppHost class-not-found) AND its directory is empty
- [[openregister-disable-cascade-500]]: Disabling the openregister app 500s the whole instance; occ itself breaks. Recover via DB appconfig + container restart
- [[openregister-docs-sig-gets-overwritten-by-parallel-deploys]]: openregister.conduction.nl/docs/sig/ (maintainability, security) went 404 three times on 2026-11-11/12 because a parallel session deployed the openregister-docs worker from a ref without docs/sig; deploy-docs.py now refuses that and a session watcher redeploys main
- [[openregister-duplicate-import-opcache-500]]: Duplicate use-imports in openregister 500'd the whole NC instance; fix = revert to HEAD + apache2ctl graceful to clear opcache
- [[or-magic-table-union-max-locks]]: OpenRegister object queries 500 with \"out of shared memory\" — raise Postgres max_locks_per_transaction
- [[or-register-import-version-gate-and-force-corruption]]: Re-importing an app's OR register JSON is gated by the APP version, not the register/schema versions; force via configurations#import corrupts the register→schema linkage
- [[removing-vendor-from-a-folder-that-backs-a-running-instance]]: A disk cleanup that deletes untracked vendor/ folders breaks a live Nextcloud instance whose apps are mounted from that folder; a /proc cwd check does not see a container mount.
- [[softwarecatalogus-hosted-envs-2026-01]]: Hosted softwarecatalogus envs as of January 2026: separate frontend and Nextcloud backend hosts, credentials in CLAUDE.local.md, no database access so fixes go through the API
- [[starting-a-dozen-lanes-at-once-crashed-wsl]]: 9 Oct 2026 WSL restarted three times in 13 minutes right after I resumed 9 lanes and started 4 more on a just-booted machine (load 65, 6 GB free); every restart killed all lanes and emptied the custom_apps mounts
- [[toml-keys-after-a-table-header-belong-to-that-table]]: wrangler routes emitted after [assets] parsed as assets.routes, so no custom domain was ever created and the documented route reconciliation never ran
- [[updating-apps-on-cloud-conduction-nl]]: cloud.conduction.nl is Nextcloud AIO 34; apps update through the appstore OCS POST with strict password, and a big version jump can leave it in maintenance needing occ upgrade (server only)
- [[wip-preserve-conflict-markers]]: WIP-preserve commits can bake merge-conflict markers into files — grep before merging/pushing preserved branches
- [[wrangler-login-cannot-edit-redirect-rules-openwoo-app]]: The openwoo.app redirect to openwoo.conduction.nl is a dynamic Cloudflare redirect rule in the openwoo.app zone, not in any repo; wrangler login cannot read or edit redirect or page rules
- [[wsl-docker-bindmount-postgres-crash]]: Dev env down (localhost:8080) after WSL/Docker restart = openregister-postgres bind-mount cache corruption; fix by recreating the container

<!-- MEMBERS:END -->
