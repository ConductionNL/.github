# App deployment template

`templates/app-deploy/` holds one set of deployment files for every Conduction Nextcloud app: an evaluation image, a compose file, a Helm chart and the workflow that publishes the image. They are parameterised by the app id only.

It is opt-in per app. Nothing changes in an app until someone renders the template into it.

## What an app gets

| File in the app | What it does |
|---|---|
| `Dockerfile`, `.dockerignore` | Builds the official Nextcloud image with the app (built from the repository) and OpenRegister (from its release, SHA-256 checked). |
| `docker/entrypoint-hooks/before-starting/10-image-apps.sh` | On every start: copies a newer baked app over the persistent copy, runs `occ upgrade` when needed and enables both apps. |
| `docker-compose.yml` | Nextcloud from that image, PostgreSQL and Redis. Goes to `docker/docker-compose.yml` when the app already has a root compose file. |
| `charts/<app>/` | Helm chart over the official Nextcloud chart, with the same image. |
| `.github/workflows/container-image.yml` | Publishes `ghcr.io/conductionnl/<app>`: version and `latest` for a stable release, `edge` for a beta or unstable one. |

## How it hooks into the release workflows

The shared release workflows (`release.yml`, `release-beta.yml`, `release-stable.yml`) need no new input. Two things connect them:

- **The tarball.** All three exclude `Dockerfile`, `.dockerignore` and `charts/` from the App Store package, next to the existing `docker/` and `docker-compose.yml` exclusions. An app that renders the template ships the same package as before.
- **The image.** A release made with the workflow token starts no other workflow, so `container-image.yml` listens for the app's `Release` run to complete (`workflow_run`) and builds the newest release it finds. It also runs on a manually published release and on `workflow_dispatch` with a tag.

## Using it

```bash
templates/app-deploy/render.sh <app-id> <path-to-app-repo>
```

The script checks the id against `appinfo/info.xml`, writes the files and prints a README section. It only overwrites files it wrote before. Change the template in this repository, then render it again; never edit an app's copy.

Checks for a render are in [templates/app-deploy/README.md](../templates/app-deploy/README.md).

## Limits

- The image is for trying an app and for test environments. Production installs come from the Nextcloud App Store.
- A new GHCR package is private until an organisation owner makes it public.
