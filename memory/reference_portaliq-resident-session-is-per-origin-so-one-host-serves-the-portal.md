---
name: portaliq-resident-session-is-per-origin-so-one-host-serves-the-portal
description: "A portaliq resident session is a bearer token in the tab's sessionStorage, keyed by origin, so a portal must live on one host (mijn. redirects to the main domain); a Nextcloud app also cannot answer at the instance root, so a portal domain's / needs a redirect in app start-up code"
metadata:
  type: reference
  node_type: memory
  hub: hub_patterns-openregister-and-ui
  harvested_from: 47dfbae6-4ab7-4e69-8834-7d260b08c51c.md
  harvest_run: 2026-10-26-0903
  visibility: public
---

Found 13 Oct 2026 designing zuiddrecht.nl / mijn.zuiddrecht.nl / cloud.zuiddrecht.nl (portaliq #1542, #1544).

- **Session:** the resident's portal session is not a cookie but a bearer in `sessionStorage` (`portaliq.session.token`), per origin and per tab. Signing in on `mijn.` and following a link to `zuiddrecht.nl/mijn` means signing in again; even a new tab on the same origin starts signed out. Decision: `mijn.zuiddrecht.nl` redirects to `zuiddrecht.nl/mijn`. The Nextcloud session cookie is host-only, so staff on `cloud.` are unaffected.
- **Root:** `/` of the instance belongs to Nextcloud; an app route cannot answer there. portaliq #1544 redirects `/` on a verified portal domain to the site from the app's start-up code, the only spot that runs before Nextcloud's own redirect (one extra portal lookup per `/` request on every host). Short addresses like `zuiddrecht.nl/afval` need `servedAtRoot` on the domain plus a gateway or nginx rewrite to `/index.php/apps/portaliq/site/{path}`.
- **Portal choice** is only by verified host (TXT verification per domain); an unknown or forged host gets 404.
- **Links:** an app behind the platform must find its own instance; portaliq #1600 falls back to the request's address and port when `overwrite.cli.url` does not answer. Share links from openregister used to pick an arbitrary trusted domain (`nextcloud:8080`); since #4607 they use the visitor's host and cron uses `overwrite.cli.url`, so a tenant must set that to its public address.

Related: [[nextcloud-registration-app-as-the-portal-sign-up-door]] [[the-8080-overwrite-cli-url-needs-the-port]]
