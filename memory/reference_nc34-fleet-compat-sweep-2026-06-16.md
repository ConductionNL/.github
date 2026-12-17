---
name: nc34-fleet-compat-sweep-2026-06-16
description: "NC34 fleet compatibility sweep — removed OC\\Server getters, PHP 8.4, per-app results"
metadata:
  node_type: memory
  type: reference
  originSessionId: 57579ba7-dfdf-4969-906d-8f10aafbd07d
  hub: ops-incidents
  visibility: public
---

NC34 compatibility sweep across the whole Conduction fleet (16 enabled apps), run on the clean **nc34-test** container (NC 34.0.0, **PHP 8.4.22**, port 8095).

**NC34 REMOVES the `\OC::$server->getXxx()` magic getters** (and `\OC\Server::` static equivs). Verified REMOVED in NC34: `getGroupManager, getUserManager, getUserSession, getConfig, getDatabaseConnection, getLogger, getL10NFactory, getRootFolder, getURLGenerator, getSecureRandom, getEventDispatcher`. Still PRESENT: `getUserFolder, getL10N`. **Fix pattern:** `\OC::$server->getGroupManager()` → `\OCP\Server::get(\OCP\IGroupManager::class)` (or inject via constructor). This is THE common NC-major casualty — grep `server->getXxx(` first when an app fatals on NC34.

**PHP 8.4:** NC34 image runs PHP 8.4.22. No fleet app pins `php max-version` below 8.4 (scholiq caps at 8.4 = OK; rest unbounded). PHP 8.4 is NOT a blocker.

**SWEEP METHOD:** `occ app:install <id> --allow-unstable --keep-disabled` + `occ app:enable <id> --force` for all 16, then `occ maintenance:repair --include-expensive`, then grep current **dev working trees** for removed getters (the store-published builds are STALE — testing them flags already-fixed-in-dev code).

**RESULT — all 16 enable on NC34/PHP8.4.** Current-dev removed-getter surface = only **openconnector** (`lib/Service/UserService.php` getDatabaseConnection:367 + getL10NFactory:422) → FIXED + merged dev (`f0440e8`) → beta (`ee2c487f`), semrel caller preserved. `mydash` getLogger hit = FALSE POSITIVE (docblock comment). `softwarecatalog` (store 0.1.142-beta fatals on getGroupManager in SettingsService::createRequiredUserGroups during repair → crashed instance into maintenance/503) and `openbuild` (store InitializeSettings "can't be instantiated") are OLD STORE BUILDS; their **dev branches are already clean** — they just need a fresh release.

**DELIVERY (DONE 2026-06-16):** rolled ALL 16 apps dev→beta so each ships an NC34 build when CI recovers — verified every beta = NCmax=34 + working `release-semrel-beta.yml@main` caller. **MERGE GOTCHA:** dev has the ABANDONED `release-beta.yml@main` caller, beta has the good `release-semrel-beta.yml@main`; `git merge -X theirs origin/development` clobbers beta's caller → must restore beta's `.forgejo/workflows/release-beta.yml` AFTER merge. RESTORE BUG: `git checkout origin/beta -- fileA fileB` is atomic — if an app's beta lacks `release-stable.yml`, the whole checkout fails and restores NEITHER (silently with 2>/dev/null) → clobbered decidesk/docudesk/shillinq/softwarecatalog; fix = restore each file separately OR rewrite the canonical caller (name/on/jobs.release.uses semrel + with.app-name=$app). Publishing still gated on the **Codeberg runner jam** (`context deadline exceeded` on podman.sock; opencatalogi 1.1.0-beta.3 + openconnector 0.3.0-beta.2 queued via workflow_dispatch). 3 GitHub ExApp wrappers (keycloak/n8n/open-webui) bumped 33→34 on `main` directly (no dev/beta flow).

**NOT NC34 (separate axis — OpenRegister 2.0 stricter validation):** repair WARNINGs on register bootstrap — pipelinq `outcome` enum rejects 'opgelost', procest `caseType` wants uuid not 'omgevingsvergunning', decidesk config import fail, shillinq KOR seeding runs as Anonymous (no create perm). These are OR-2.0 seed-data validation issues, non-fatal, fix in each app's seed config. See [[nc34-clean-install-validation-2026-06-15]].
