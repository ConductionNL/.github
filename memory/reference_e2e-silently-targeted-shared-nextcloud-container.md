---
name: e2e-silently-targeted-shared-nextcloud-container
description: "Two separate mechanisms by which e2e suites and deploy scripts silently hit the SHARED nextcloud container instead of their own isolated one — invalidating results and writing into other people's checkouts"
metadata:
  node_type: memory
  type: reference
  originSessionId: ed6daf19-d045-46b0-b960-6a16988be8ce
  modified: 2026-07-30T00:15:43.941Z
  hub: hub_patterns-tests-and-e2e
  visibility: public
---

2026-07-29/30. In one session, **two different apps** were found silently operating against the
shared `nextcloud` dev container instead of their own isolated e2e instance. Both looked green.
Neither errored. One invalidated a whole session of measurements.

## Mechanism 1 — substring container match in a deploy script

`tools/deploy-to-launchpad.sh` resolved its target as:

```sh
CID="$(docker ps -qf name=nextcloud | head -1)"
```

`-f name=` is a **substring** match. It resolved to the shared `nextcloud` container, not
`lp-vue3-e2e`. Two consequences:

1. Every app-source fix went to the wrong instance, so the suite (running against
   `localhost:8098` → `lp-vue3-e2e`) never saw any of them. Only test-file edits (read off
   disk by Playwright) and API-based fixtures had any effect. **A 65→69→70 "improvement"
   had to be retracted.**
2. The shared container **bind-mounts** `/var/www/html/custom_apps/launchpad` to the real
   host checkout, so `docker cp` wrote *through* the mount onto disk — deploying into
   somebody's working tree. (Same trap as
   [[hermiq-bindmount-docker-cp-writes-checkout]].)

🔑 Fix: name the container explicitly, make it overridable by env var, and **fail loudly if
the resolved container's app path is a bind mount** — that means it is not a disposable
instance.

## Mechanism 2 — specs computing their own base URL

Eleven openbuild specs did:

```js
const BASE_URL = process.env.NC_BASE_URL ?? 'http://localhost:8080'
```

ignoring `PLAYWRIGHT_BASE_URL` entirely. With `NC_BASE_URL` unset and the suite configured
for `:8099`, every one fell through to `:8080` — the shared container. Worse, **write paths
went there too**, so runs may have been creating fixture apps and schemas on a shared
environment.

Signature to look for: one spec that creates a fixture with a **relative** `goto` (honouring
`config.baseURL`) and then opens the page with an **absolute** `${BASE_URL}/…`. The fixture
exists on one instance and the page is opened on the other — six scenarios failed on a
fixture that was fine.

🔑 Fix: one shared `support/baseUrl.ts` with `PLAYWRIGHT_BASE_URL` first, so absolute and
relative navigation in a single spec cannot disagree.

## How to detect

- `docker inspect <c> --format '{{range .Mounts}}{{.Type}} -> {{.Destination}}{{"\n"}}{{end}}'`
  — a disposable e2e instance should show `volume`, not `bind`.
- Compare the deployed bundle's mtime inside the container against your local build.
- Write a unique marker into the container's file and confirm it round-trips through the HTTP
  fetch the suite actually uses. That is what finally proved mechanism 1.

Same family as [[semrel-green-release-publishes-nothing]] and
[[gridstack-dual-package-zero-width-items]]: **a mechanism that looks connected and isn't.**
See also [[api-green-is-not-ui-green]], [[no-deploy-to-shared-dev-instance]].
