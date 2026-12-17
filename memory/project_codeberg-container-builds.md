---
name: codeberg-container-builds
description: Codeberg shared runners CANNOT build container images (no docker/socket/buildah/podman) — woo/tilburg container CI needs a self-hosted Forgejo runner
metadata:
  node_type: memory
  type: project
  originSessionId: c4e0e27b-5553-4e68-a64c-51aa038108f5
  hub: ops-incidents
  visibility: public
---

2026-06-03: Porting container builds to Codeberg for **woo-website-template-apiv2** (image `ghcr.io/conductionnl/woo-website-v2`, Gatsby PWA, `pwa/Dockerfile`, port 8080, built on GH via `docker compose build/push` in `.github/workflows/dockerimage.yml`, ~132MB) and **tilburg-woo-ui** (image `tilburg-woo-ui`, React/Yarn4+nginx, `Dockerfile`, port 81, GH `docker/build-push-action` in `.github/workflows/build-and-deploy.yml`, ~76MB but ~1,343 tags). `openwoo-app-website` is a Docusaurus docs site, NOT a container.

**RESOLVED 2026-06-03: both images LIVE via kaniko on shared runners, NO self-hosted runner needed.** `codeberg.org/conduction/tilburg-woo-ui` (8m18s build) + `codeberg.org/conduction/woo-website-v2` (6m22s) — both `latest` + `sha-<short>`. Working pattern (`.forgejo/workflows/build-image.yml`): `runs-on: codeberg-medium`, `container: gcr.io/kaniko-project/executor:v1.23.2-debug`, single `shell: sh` step writes `/kaniko/.docker/config.json` from `secrets.CODEBERG_USERNAME`+`CODEBERG_TOKEN` (base64 user:token), then `/kaniko/executor --context git://codeberg.org/Conduction/<repo>.git#${GITHUB_SHA} [--context-sub-path pwa] --dockerfile <Dockerfile|Dockerfile-in-subpath> --destination codeberg.org/conduction/<image>:latest --destination ...:sha-<short>`. PUSH needs the org `CODEBERG_TOKEN` secret to have **`read:package`+`write:package`** scope (write:repository alone gives a scope-JWT but 401s on the manifest PUT — proven). woo had a real repo Dockerfile bug: builder set `NODE_ENV=production` before `npm ci` → skipped devDeps → `patch-package` postinstall 127; fixed with `npm ci --include=dev`. Both builds fit the 10-min medium cap. Logs unreadable on Codeberg → diagnose container build errors by reproducing `docker build` LOCALLY (local docker daemon at /usr/bin/docker; crane at ~/conduction-cf-failover/ghcr-evacuate/bin/crane).

**(historical) Codeberg SHARED runners have NO docker daemon** (can't `docker build`), but kaniko (daemonless, as the job `container:`) works — see above.
**HARD BLOCKER (superseded): Codeberg SHARED runners have NO image-build capability.** Probe (`_dockerprobe` in Conduction/.github, status-encoded jobs since logs are member-gated) — ALL failed: `docker version`, `/var/run/docker.sock`, `buildah`, `podman`, trivial `docker build`. So you cannot build images on `codeberg-tiny/small/medium`. hydra's `hydra-image.yml` uses `runs-on: ubuntu-latest` = a SELF-HOSTED runner (and hydra has 0 runs on Codeberg → that runner isn't actually registered yet).

**Options:** (A) RECOMMENDED — stand up a self-hosted Forgejo runner with Docker, register a label (e.g. `self-hosted`/`docker-build`), then the two draft workflows run there pushing to `codeberg.org/conduction/<image>` (login `docker/login-action@v4` registry=codeberg.org, user=`CODEBERG_USERNAME`, pass=`CODEBERG_TOKEN`; NB hydra uses `FORGEJO_TOKEN`+github.actor — confirm which secret is populated). (B) interim — build elsewhere + `crane copy` to Codeberg registry (the [[github-to-codeberg-migration]] ghcr-evacuate approach already validated; tooling at ~/conduction-cf-failover/ghcr-evacuate). Drop `type=gha` build cache (unsupported). 50GiB packages quota request still outstanding (tilburg tag explosion). Draft `.forgejo/workflows/build-image.yml` for both are ready (in session transcript) — just need a runner label. See [[codeberg-actions-stuck-reusable-uses]] for the other 6 Forgejo gotchas.
