---
name: dev-env-startup-traps
description: Five silent defects that made a reset bring the fleet up inactive — stale ghcr token denies a PUBLIC image, a missing bind source bricks the container on restart, and enable/vendor/JS each lie separately.
metadata:
  type: reference
  node_type: memory
  hub: dev-environment
  visibility: public
---

Investigated 2026-08-27 after a reset left every app inactive. Fixed in
`.github` `fix/dev-env-clean-startup` (dev-up.sh + docker-compose.yml) and
hydra `fix/clean-env-skill-points-at-a-real-script`.

🔴🔥**A STALE ghcr.io CREDENTIAL MAKES A *PUBLIC* IMAGE UNPULLABLE.** Docker
sends the dead token instead of falling back to anonymous, and the registry
answers `denied: denied` — which reads exactly like "this image is private".
The image pulled anonymously the whole time (`curl` the manifest with an anon
token to prove it). `docker logout ghcr.io` was the entire fix. One expired
token stopped `docker compose up` and therefore the whole stack.

🔴🔥**`docker compose up` SILENTLY CREATES A MISSING BIND SOURCE; `docker
restart` REFUSES TO AND KILLS THE CONTAINER.** `../openregister/custom_apps/
collectives` did not exist on the host. Fresh starts looked fine (an empty app
dir appeared); the next restart died with `OCI runtime create failed … no such
file or directory` → `Exited (127)`. Same mechanism left `zaakafhandelapp` as a
**root-owned** empty dir, which then blocked `git submodule update --init`.
🔑 An empty app dir inside the container has three different causes — missing
mount source, empty checkout, raced mount — and only the third is fixed by
restarting. Restarting for the first one is what breaks it.

🔴🔥**AN APP-ENABLE LIST OF *DIRECTORY* NAMES SKIPS IN SILENCE.** dev-up.sh's
hardcoded `CONDUCTION_APPS` still said openconnector/docudesk/procest/
larpingapp/scholiq/decidesk/doriath/hrmq/openbuild/softwarecatalog where NC
wants integriq/filinq/dossiq/larpinq/learniq/decidiq/keepiq/humaniq/buildiq/
stackiq. It grepped those names against the Disabled block, matched nothing,
and printed a healthy `re-enabling petstore / ok` while 11 fleet apps sat
disabled. Fix = **derive the set from the compose mounts** (a mount destination
IS the app id). ⚠️`docker inspect` cannot be the source: on Docker Desktop/WSL2
seven mounts report an opaque `/run/desktop/mnt/host/wsl/...<sha>` Source.

🔴🔥**`occ app:enable` REPORTS SUCCESS FOR AN APP THAT CANNOT RUN.** Two ways:
missing `vendor/autoload.php` (app fatals every request, logging only an
`include_once … Failed to open stream` warning — 8 apps were like this), and a
pre-rename `js/<old-id>-main.js` (enabled, routes answer 200, page renders
**blank** — 5 apps). Neither is visible in `occ app:list`. keepiq was the honest
one: it needed a vendored class at repair time so it refused outright with
`Class "Ramsey\Uuid\Uuid" not found` — same defect, loud instead of silent.

🔑 **Composer traps when healing vendor/:** container-side composer runs leave
root-owned files in `vendor/` *and* in `~/.cache/composer`; a host `composer
install` then dies mid-extraction on `Could not delete …` leaving a
**half-installed tree with no autoload.php**. Chown both first. Use
`--ignore-platform-reqs`: host CLI is PHP 8.3 without ext-bcmath/ext-intl while
the code runs on the container's 8.4 which has both, so the platform check is
measuring the wrong PHP. Versions still come from the lock.

🔑 **A `.git/config` SUBMODULE URL OVERRIDE IS INVISIBLE UNTIL THE FIRST
`--init`.** Seven submodules carried codeberg.org overrides while `.gitmodules`
said GitHub. Inert for the six already cloned — their own remotes were GitHub —
so nothing ever surfaced it; it bit only on the one that was NOT cloned. Fixed
with `git submodule sync`. `.gitmodules` also named five repos by their
PRE-RENAME slug (OpenConnector, DocuDesk, LarpingNextApp, softwarecatalog,
ZaakAfhandelApp) which resolved only through GitHub's redirect — now canonical.

🔑 **A CHAR-COUNT THRESHOLD IS NOT A RENDER CHECK.** My Playwright smoke run
flagged launchpad/pipelinq/openregister as BLANK at <400 chars. Screenshots showed
a legitimate "No dashboards available" empty state, a 7-step setup wizard, and a
full nav with a loading dashboard. All 14 apps rendered. ⚠️the shared 503 every
app logs is `hermiq/api/chat/health` (LLM backend not running locally) — an
environment condition, not a defect.

Also fixed: `ext-soap` now ships in the dev image
(`.github/docker/nextcloud/Dockerfile`, `conduction/nextcloud:34.0.0-apache-soap`,
with an in-build `php -m | grep -qx soap` assertion); the stale clean-env skill
copy is synced in decidesk/openbuild/pipelinq/procest/shillinq.
⚠️`opencatalogi/.hydra` is a ROOT-OWNED stale Codeberg clone of hydra, untracked —
leftover from a pipeline run, not a skill copy to maintain.

See [[would-the-instrument-say-the-same-thing-if-it-were-broken]],
[[a-working-remote-url-is-not-the-current-repo-name]] and
[[a-cross-app-id-reference-is-a-runtime-lookup]].

**Added 27 Nov 2026, two more traps:**
- `docker compose up` can fail with `all predefined address pools have been fully subnetted`: the many stacks on this box used up Docker's default pools. Do not prune other sessions' networks; give your stack a compose override with an explicit `networks.default.ipam.config[].subnet` (e.g. `10.250.77.0/24`). Seen on [[zuiddrecht-demo-repo]].
- `gh api --input <file>` cannot read files under the session scratchpad in `/tmp/claude-1000` ("no such file or directory" while `ls` shows it). Pipe instead: `jq ... file | gh api ... --input -`.
