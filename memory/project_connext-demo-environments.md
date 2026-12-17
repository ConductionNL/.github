---
name: connext-demo-environments
description: "The 2026-08-28 programme giving every fleet app a one-file demo environment, a setup page and an academy tutorial"
metadata:
  node_type: memory
  type: project
  originSessionId: c0c5d485-dfc3-4b5e-9df1-7fe144d23bab
  modified: 2026-08-29T09:18:12.735Z
  hub: hub_programmes
  visibility: public
---

Goal: anyone can run any Connext app locally from **one compose file**, with no
PHP, Node or checkout. Demo environments, explicitly **not** dev environments —
so nothing is bind-mounted.

## Shipped 2026-08-28 (all merged to `development`)

- `<repo>-compose.yaml` at the root of all 21 apps. Postgres + Nextcloud 34,
  installs openregister (required) + thematiq + integriq (optional) + the app
  from **release tarballs**, enabled in dependency order. Ports 8600–8620.
- `docs/Installation/demo-environment.md` per app.
- 21 academy tutorials on conduction-website (`run-<app>-locally`) plus the
  ecosystem tutorial `set-up-the-connext-ecosystem` and
  `static/connext/connext-compose.yml`.
- `openregister/tests/demo-e2e/` — a Playwright suite that checks a booted demo
  the way its docs say to. Outside `tests/e2e/` AND named in jest's ignore list
  → [[two-test-collectors-with-opposite-exclusions]].

## Why no bind mounts, ever

Nextcloud installs/updates an app by DELETING its directory and extracting an
archive over it → [[occ-upgrade-overwrites-bind-mounted-app-source]]. And a
release tarball is a COMPLETE app (`vendor/` + built `js/`); a clone is not, and
a missing `vendor/` warns once and keeps loading.

## Verified by booting, not by reading

`portaliq` demo: 4 apps enabled, **17 registers, 86 schemas, 13 magic tables**
for its own register (was 2 of 13 before the OpenRegister pending-schema-ref
fix), portal content API returning a real site. `shillinq` demo: 17 registers,
587 schemas, 579 tables. e2e 6 passed / 4 passed + 2 skipped, and shown to FAIL
on two deliberate controls.

## Open

- ✅ **RESOLVED 2026-08-29. www.conduction.nl deploys again.** The cause was one
  missing permission on the org secret `CF_API_TOKEN`; Ruben added
  `Cloudflare Pages: Edit` in the Cloudflare dashboard and the very next run
  uploaded 1288 files and completed. **All 21 tutorials are LIVE** (all were 404
  before, including the ecosystem tutorial merged days earlier), serving real
  content, and `/connext/connext-compose.yml` downloads and parses.
  🔑 Diagnosed by a preflight already in deploy.yml that probes the Pages LIST
  endpoint — it named the exact permission, so no guessing was needed.
- ⚠️ **That preflight now CRIES WOLF on a healthy deploy.** Its Pages-list probe
  is still refused with the added permission, so it emits `##[error] The deploy
  below will fail...` and then the deploy succeeds. It is `continue-on-error`,
  so it blocks nothing, but a successful run now carries a red annotation — the
  inverse of the usual trap, and just as misleading. Probe something the working
  token can answer, or downgrade it to a warning.
- ✅ openregister #2978 (compose + docs + e2e) and #2975 (beta→main) both
  merged. `v1.1.7` stable exists on GitHub with its tarball.
- 🔴 **`v1.1.7` never reached the App Store** — the upload is refused with
  `HTTP 403 {"detail":"You do not have permission to perform this action."}`
  AFTER signing succeeds. The store's newest openregister is
  `1.1.6-beta.20260820205738`, so App Store users do NOT have the
  pending-schema-ref fix. Fix: add the `NEXTCLOUD_APPSTORE_TOKEN` account as an
  owner/co-maintainer at apps.nextcloud.com/account/authors. Detail in
  [[seven-fleet-apps-cannot-publish-a-release]].
- ✅ **The e2e was re-run against exactly what shipped**: the spec fetched from
  `development` against a demo booted from the `development` compose, nothing
  local in the loop. 6/6 passed; the not-installed control still failed 2; the
  portaliq register showed **13 magic tables**. Docker had gone down and is
  Docker Desktop, not a Linux service — see the MEMORY.md entry, `sudo service
  docker start` does nothing here.

## Per-app docs sites — RESOLVED 2026-08-29

All 21 apps now serve `docs/Installation/demo-environment` (21/21) and all 13
renamed apps 301 their retired hostname to the canonical one (13/13), deep link
and query string preserved. Four separate faults had to be fixed, and any one of
them alone would have kept the sites dark:

1. **Trigger.** 9 callers listened on a `documentation` branch nobody had pushed
   since 2026-05-25 → [[per-app-docs-publish-from-a-branch-nobody-pushes]].
2. **Secrets.** Those same callers mapped none, so the callee's publish step
   skipped on its own `if:` guard and the run went GREEN having changed nothing.
3. **Redirect never ran.** The asset server answers before the Worker; the
   canonical-host script only executes with `run_worker_first = true`
   (.github#636).
4. **Routes silently ignored.** `routes` emitted after `[assets]` parsed as
   `assets.routes` → [[toml-keys-after-a-table-header-belong-to-that-table]]
   (.github#638). This is why portaliq/hermiq had no DNS.

Plus opencatalogi's docs BUILD was broken independently: `<http://…>` autolinks
that MDX 3 parses as JSX (opencatalogi#1219).

⚠️ **The workflow's own "Verify the LIVE site serves this build" step compares
only the homepage `<title>`**, which does not change when a page is added — so
it reported success throughout. Check a page you actually added.
