---
name: fleet-deliver-and-footer-nav-2026-06-12
description: "2026-06-12 fleet code-to-development sweep (13 PRs, all merged) + CnAppNav footer-slot fix verified on 14 apps; Codeberg throttle/stuck-checker recipes; openbuild local-lib version gate"
metadata:
  node_type: memory
  type: project
  originSessionId: 2a9663ea-0feb-414e-aa5d-83dc0a5fb74d
  hub: hub_programmes
  visibility: public
---

2026-06-12 DONE — two programmes completed same day:

**1. "All code to development" sweep — 13 PRs, ALL MERGED:** financeq #1, purchaseq #1 (main scaffold→development), pipelinq #264 (i18n+apphost spec) + #266 (footer cleanup), larpingapp #15, shillinq #308 + #310, openbuild #51, petstore #2 (base=main, no development branch), decidesk #50, softwarecatalog #28 (footer sections + 31-language EU pack + l10n parity gate), doriath #24 + #25 (eslint peer-dep fix), scholiq #14. adopt-apphost OpenSpec proposals delivered to 7 repos. app-versions had only docs build artifacts (skipped). scholiq is NOT installed in the dev container (the /apps/scholiq 404 is absence, not breakage).

**2. Footer-nav fix (Documentation / Features & roadmap / Settings bottom placement):** root cause = CnAppNav rendered section:"footer" items INSIDE the scroll list via NcAppNavigationItem `pinned` (margin-top:auto only bottom-pins while the list doesn't overflow → long menus like pipelinq-44/procest-41 showed them mid-scroll). Fixed: render footerItems in NcAppNavigation's **#footer slot** in `.cn-app-nav__footer-list` above the settings foldout (nc-vue commits 5a195f2f + 02bb31a5 on development, merged to beta db796fbc). All 14 installed apps rebuilt + verified in browser (footer-list present everywhere). pipelinq's BillingApproval cross-link moved out of footer (#266); softwarecatalog sections settings→footer (#28).

**Gotchas captured:**
- **openbuild webpack gates the local-lib alias on `../nextcloud-vue/package.json` version satisfying the app's declared range** — the field was stale ("1.0.0-beta.5") so openbuild silently bundled npm beta.111. Fixed by syncing the field to the latest published beta (02bb31a5). If a local-lib fix "doesn't arrive" in one app only, grep its build log for "Ignoring local".
- **Codeberg PR-create throttles**: 5-issues-per-5-min + 7-per-10-min + "similarly named" per-hour (PR titles count as issues). Space creations ~75s AND make titles genuinely distinct per repo.
- **Forgejo merge HTTP 405 "Please try again later" = PR mergeability checker stuck**, NOT a rate limit. Fix: push an (empty) commit to the head branch to re-enqueue the check → merge succeeds seconds later.
- **git push "remote end hung up"/HTTP 400 to one repo** can be transient Codeberg flakiness — retry in 10 min before deep-diagnosing; `git credential fill` can serve a broken store entry (use the `oauth2:` line from ~/.git-credentials directly, user rubenvdlinde).
- **>2 concurrent webpack builds OOM-kill the 22GB WSL VM** (kills the harness shell too, exit 137). Fleet rebuilds: strictly sequential.
- **doriath eslint ERESOLVE recipe** (= petstore's): devDep eslint-import-resolver-typescript ~3.8.7 + override @typescript-eslint/utils ^7.18.0.
- Deploy drift: openconnector/doriath/openbuild/petstore are NOT bind-mounted — `docker cp <app>/js/. nextcloud:/var/www/html/custom_apps/<app>/js/` + chown www-data.

**3. Documentation-URL convention sweep (same day):** every app's nav Documentation href must be `https://<app>.conduction.nl` (all sites verified live HTTP 200; docs.scholiq.nl was DEAD). Fixed 9 apps (procest gitbook→, swc/openbuild/petstore codeberg→, zaa/decidesk/doriath/shillinq bare conduction.nl→, scholiq dead→). `documentationUrl` page-config keys were already all correct — only nav hrefs drift. ALL 9 MERGED + verified on origin: procest #74, softwarecatalog #29, zaakafhandelapp #6 (+ its stranded reconcile-branch i18n commit), scholiq #15, decidesk #59, doriath #26, shillinq #313, openbuild #52, petstore #6 (base=main). GOTCHA: Codeberg raw-manifest verify URL is `https://codeberg.org/Conduction/<repo>/raw/branch/<branch>/<path>` — the `/api/v1/.../raw/<path>?ref=` form returns a 97-byte "target couldn't be found" error that JSON-parses to an empty menu (false negative). financeq/purchaseq have no Documentation nav entry yet (scaffolds). NOTE: zaakafhandelapp repo has an AMBIGUOUS local ref `development` (stale local branch ≠ origin/development; real work was on `reconcile`) — disambiguate with refs/remotes/origin/development.

**PENDING:** npm @conduction/nextcloud-vue beta.112 release queued in Codeberg CI (beta branch db796fbc; still beta.111 on npm at session end) — contains useDataSource getter-form fix + CnAppNav footer fix; after publish, fleet apps' CI builds get both. Verify with `npm view @conduction/nextcloud-vue dist-tags.beta`.
