---
name: bind-mount-app-for-testing
description: "When iterating on an app's UI/PHP/tests inside the dev container, bind-mount the host checkout into custom_apps so changes propagate without docker cp"
metadata:
  node_type: memory
  type: feedback
  originSessionId: c702c6d9-f4d3-4a3d-9064-7f49ee97a46e
  hub: dev-environment
  visibility: public
---

When actively developing an app that the dev container serves, the host
checkout MUST be bind-mounted into `/var/www/html/custom_apps/{app}` —
otherwise every edit cycle becomes "edit on host → `docker cp` → repeat",
and stale bundles silently break the UI (the user opens
`localhost:8080/apps/{app}` and sees an empty page because the
container is still serving the previous build).

**Why:** in `.github/docker-compose.yml`, most Conduction apps already
have bind mounts (`decidesk`, `opencatalogi`, `valtimo`, `procest`,
`openregister`, …) but `openconnector` does NOT — it lives only in the
`openregister_nextcloud` docker volume. That's the layout I hit
2026-05-21: rebuilt the bundle on host, `docker cp`'d it once, then
forgot the next iteration → the container kept serving an older
version while I assumed it was up-to-date. The user saw a blank app.

**How to apply:**
1. When picking up active work on any Conduction app, first check `docker inspect nextcloud --format '{{range .Mounts}}{{.Source}} -> {{.Destination}}{{"\n"}}{{end}}' | grep <app>`. If absent, add the bind line to `.github/docker-compose.yml` (mirror the existing entries):
   `- ${PWD}/../<app>:/var/www/html/custom_apps/<app>`
   then `docker compose up -d nextcloud` to apply.
2. After every `npm run build` on the host, the new `js/openconnector-main.js` is immediately visible at `/custom_apps/openconnector/js/openconnector-main.js` inside the container — no `docker cp` step needed. Same for `lib/` PHP changes (`apache2ctl graceful` still required to clear opcache).
3. The volume-only layout has ONE benefit: it survives a container recreate without re-mounting the host. For an app you're not actively iterating on, the volume is fine. The moment you start changing code daily, bind-mount it.

Related: [[app-served-paths]] documents the broader "which path is served from where" puzzle.
