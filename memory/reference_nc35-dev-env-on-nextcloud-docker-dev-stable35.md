---
name: nc35-dev-env-on-nextcloud-docker-dev-stable35
description: "How the NC 35 test instance at http://nextcloud.local was brought up from nextcloud-docker-dev on stable35 (2026-09-22), separate from the NC 34 :8080 instance, and the traps on the way: PHP 83, a five-majors-stale shipped app_api, broken credsStore, subnet collision, ExApps absent from apps.json"
metadata:
  type: reference
  node_type: memory
  hub: dev-environment
  harvested_from: 2de96f13-c99e-4aeb-a254-c4defcf4624e.md
  visibility: public
---

Two instances exist: **:8080 = NC 34**, compose project `openregister` (`apps-extra/.github`), container literally named `nextcloud`. **http://nextcloud.local = NC 35.0.1 RC1**, the `nextcloud-docker-dev` stack (project `master`, admin/admin, proxy on 127.0.0.1:80). `http://localhost/` answers 503 there: the proxy routes by vhost, not a fault.

Bring-up on 2026-09-22 (server checkout `workspace/server`):
- The clone was single-branch (`remote.origin.fetch` = master only), so `git switch stable35` updated the tree but left HEAD on master. Widen the refspec, then switch; update the `3rdparty` submodule.
- `.env` `PHP_VERSION=83`: stable35's `lib/versioncheck.php` refuses < 8.3. Images `ghcr.io/juliusknorr/nextcloud-dev-php83/php84` exist.
- `apps-extra/` is untracked in the server repo, so a branch switch does not touch the apps; it is registered NON-writable, store installs land in `apps-writable` (a volume), `apps-shared` binds `data/apps-extra`.
- Shipped `app_api` in the tree was **3.2.3, max-version 30**; being in `core/shipped.json`, occ refuses to remove or upgrade it. Replaced in place with tag `v35.0.0` (ships built JS).
- The Docker Socket Proxy daemon is deprecated "for removal in NC 35"; the compose offers only `appapi-dsp` (https variant has no cert). HaRP is the replacement and is not in the compose.
- `credsStore: desktop.exe` fails from WSL (`exec format error`) so every pull failed; worked around with a scoped `DOCKER_CONFIG`, global config untouched.
- `192.168.21.0/24` collided with another session's `r4b9hd_default` (192.168.16.0/20); moved ours to 192.168.100.0/24 in `.env`.
- `apps.nextcloud.com/.../platform/<ver>/apps.json` never lists ExApps (absent for NC 34 too, where they work): do not read their absence as "no release". Control before filing.
- Fresh instance: assistant's tests need `files_external` enabled (`oc_external_mounts`).
- LLM: Ollama on the host at `host.docker.internal:11434` via `integration_openai` 5.0.0 (multi-service config) needs no disk; llm2 ships multi-GB models.

Related: [[a-bundled-require-dev-symfony-console-breaks-every-occ-on-nc35]] [[wsl-stale-bind-mount-kills-postgres]] [[dependency-bump-no-build-exercises]]
